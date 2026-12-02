import logging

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

            logger.info("User input: %s", user_text)
            logger.info("Selected action: %s", action)

            try:
                # Step 1: Check real-time questions
                result = None

                if action == "explain":
                    result = get_realtime_answer(user_text)

                # Step 2: If not real-time, use Gemini
                if result is None:
                    client = get_ai_client_instance()

                    result = generate_ai_response(
                        client=client,
                        user_text=user_text,
                        action=action,
                        model=settings.GEMINI_MODEL,
                    )

                # Step 3: Save response in database
                ChatHistory.objects.create(
                    user_message=user_text,
                    ai_response=result,
                    action=action,
                )

                logger.info("Response generated successfully")

            except ValueError as error:
                logger.warning("Validation error: %s", error)
                result = str(error)

            except genai_errors.APIError:
                logger.exception("Gemini API error")
                result = "Gemini API error. Please try again later."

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


@require_POST
def delete_chat(request, chat_id):
    chat = get_object_or_404(ChatHistory, id=chat_id)

    chat.delete()

    logger.info("Chat history deleted: %s", chat_id)

    return redirect("home")
