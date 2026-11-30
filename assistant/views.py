from django.shortcuts import render
from .forms import AssistantForm
from .services.ai_service import generate_ai_response
from .services.client_factory import get_ai_client_instance
from django.conf import settings
from .services.error_handler import get_error_message
import openai
from .services.logger import logger
import logging
from .models import ChatHistory
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

logger = logging.getLogger("assistant")


# Create your views here.


def home(request):
    # user_text = ""
    # action = ""
    result = ""

    if request.method == "POST":
        logger.info("Assistant request received")
        form = AssistantForm(request.POST)
        if form.is_valid():
            user_text = form.cleaned_data["user_text"]
            action = form.cleaned_data["action"]

            try:
                # client = MockAIClient()
                client = get_ai_client_instance()
                result = generate_ai_response(
                    client=client,
                    user_text=user_text,
                    action=action,
                    model=settings.OPENAI_MODEL,
                )
                ChatHistory.objects.create(
                    user_message=user_text,
                    ai_response=result,
                    action=action,
                )
            except ValueError as error:
                logger.warning("Input validation failed: %s", error)
                result = str(error)
            except openai.APIError as error:
                result = get_error_message(error)
            except Exception:
                logger.exception("Unexpected error occurred")

                result = "Something went wrong. Please try again."

            # result = f"Your text: {user_text}\n" f"Selected action: {action}"
    else:
        form = AssistantForm()
    history = ChatHistory.objects.order_by("-created_at")[:10]
    context = {"form": form, "result": result, "history": history}
    return render(request, "assistant/index.html", context)
    # user_text = request.POST.get("user_text", "").strip()
    # action = request.POST.get("action", "")

    # context = {"user_text": user_text, "action": action}
    # return render(request, "assistant/index.html", context)


@require_POST
def delete_chat(request, chat_id):
    chat = get_object_or_404(ChatHistory, id=chat_id)
    chat.delete()

    logger.info("Chat history deleted: %s", chat_id)

    return redirect("home")
