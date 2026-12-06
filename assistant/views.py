import logging
import httpx

from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST

from google.genai import errors as genai_errors

from .forms import AssistantForm
from .models import ChatHistory
from .services.ai_service import generate_ai_response
from .services.client_factory import get_ai_client_instance
from .services.realtime_service import get_realtime_answer

logger = logging.getLogger("assistant")


def home(request):
    result = ""

    if request.method == "POST":
        logger.info("Assistant request received")

        form = AssistantForm(request.POST)

        if form.is_valid():
            user_text = form.cleaned_data["user_text"]
            action = form.cleaned_data["action"]

            try:
                # Step 1: Check real-time questions
                result = None

                if action == "explain":
                    result = get_realtime_answer(user_text)

                # Step 2: Use Gemini if no real-time answer exists
                if result is None:
                    client = get_ai_client_instance()

                    result = generate_ai_response(
                        client=client,
                        user_text=user_text,
                        action=action,
                        model=settings.GEMINI_MODEL,
                    )

                # Step 3: Save successful response
                ChatHistory.objects.create(
                    user_message=user_text,
                    ai_response=result,
                    action=action,
                )

                logger.info("Response generated successfully")

            except ValueError as error:
                logger.warning("Validation error: %s", error)
                result = str(error)

            except httpx.TimeoutException:
                logger.exception("Gemini request timed out")
                result = "The AI service took too long to respond. " "Please try again."

            except httpx.RequestError:
                logger.exception("Gemini network connection error")
                result = (
                    "Could not connect to the AI service. "
                    "Check your internet connection and try again."
                )

            except genai_errors.APIError as error:
                logger.exception("Gemini API error")

                status_code = getattr(error, "code", None)

                if status_code == 429:
                    result = "API rate limit reached. " "Please wait and try again."

                elif status_code == 503:
                    result = (
                        "AI service is temporarily busy. " "Please try again later."
                    )

                elif status_code == 504:
                    result = "AI service timed out. " "Please try again."

                elif status_code in (400, 401, 403):
                    result = (
                        "AI API configuration or request error. "
                        "Please check the configuration."
                    )

                else:
                    result = "AI service error. Please try again later."

            except Exception:
                logger.exception("Unexpected error occurred")
                result = "Something went wrong. Please try again."

    else:
        form = AssistantForm()

    # Step 4: Get recent chat history
    history = ChatHistory.objects.order_by("-created_at")[:10]

    context = {
        "form": form,
        "result": result,
        "history": history,
    }

    return render(request, "assistant/index.html", context)


def chat_detail(request, chat_id):
    chat = get_object_or_404(ChatHistory, id=chat_id)

    context = {
        "chat": chat,
    }

    return render(
        request,
        "assistant/chat_detail.html",
        context,
    )


@require_POST
def delete_chat(request, chat_id):
    chat = get_object_or_404(ChatHistory, id=chat_id)

    chat.delete()

    logger.info("Chat history deleted: %s", chat_id)

    return redirect("home")
