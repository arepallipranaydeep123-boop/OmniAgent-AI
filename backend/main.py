from backend.gmail_oauth import register_gmail_routes
from fastapi import File, UploadFile, Form
from backend.vision_service import analyze_image
import logging

from uuid import uuid4

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Query
)

from fastapi.exceptions import RequestValidationError

from fastapi.responses import JSONResponse

from backend.config import (
    APP_NAME,
    APP_VERSION
)

from backend.auth import (
    UserSession,
    get_current_user,
    rate_limit
)

from backend.auth_routes import router as auth_router

from backend.schemas import (
    CommandRequest,
    CommandResponse
)

from backend.graph import run_command

from backend.services import SUPPORTED_APPS

from backend.memory import (
    Preferences,
    save_conversation,
    get_history,
    clear_history,
    get_preferences,
    save_preferences,
    clear_preferences
)


logging.getLogger("httpx").setLevel(logging.WARNING)


app = FastAPI(

    title=APP_NAME,

    version=APP_VERSION,

    description="Multi-user OmniAgent AI backend"

)


app.include_router(auth_router)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):

    # Avoid returning passwords or other submitted secrets.

    return JSONResponse(

        status_code=422,

        content={
            "detail": "Invalid request data"
        }

    )


@app.get("/")
def home():

    return {
        "application": APP_NAME,
        "status": "running",
        "version": APP_VERSION
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


@app.get("/api/v1/user")
def profile(

    user: UserSession = Depends(get_current_user)

):

    return {
        "user_id": user.user_id,
        "email": user.email,
        "authenticated": True
    }


@app.get("/api/v1/apps")
def applications(

    user: UserSession = Depends(get_current_user)

):

    return {
        "applications": SUPPORTED_APPS
    }


@app.get("/api/v1/history")
def history(

    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),

    user: UserSession = Depends(get_current_user)

):

    return {

        "user_id": user.user_id,

        "history": get_history(
            user,
            limit
        )

    }


@app.delete("/api/v1/history")
def delete_history(

    user: UserSession = Depends(get_current_user)

):

    clear_history(user)

    return {
        "message": "Your conversation history was cleared"
    }


@app.get("/api/v1/preferences")
def preferences(

    user: UserSession = Depends(get_current_user)

):

    return get_preferences(user)


@app.put("/api/v1/preferences")
def update_preferences(

    request: Preferences,

    user: UserSession = Depends(get_current_user)

):

    return save_preferences(

        user,

        request

    )


@app.delete("/api/v1/preferences")
def delete_preferences(

    user: UserSession = Depends(get_current_user)

):

    clear_preferences(user)

    return {
        "message": "Your saved preferences were cleared"
    }


@app.post(
    "/api/v1/command",
    response_model=CommandResponse
)
def command(

    request: CommandRequest,

    user: UserSession = Depends(get_current_user)

):

    if not request.command.strip():

        raise HTTPException(
            status_code=422,
            detail="Command cannot be empty"
        )

    rate_limit(user.user_id)

    preferences = get_preferences(user)

    language = request.language

    if language == "auto":

        language = preferences.language

    try:

        state = run_command(

            command=request.command.strip(),

            language=language,

            user_id=user.user_id

        )

        route = state["route"]

        result = state["result"]

        response = CommandResponse(

            request_id=str(uuid4()),

            user_id=user.user_id,

            application=route.application,

            intent=route.intent,

            **result

        )

    except Exception as error:

        logging.getLogger(__name__).warning(

            "Command failed: %s",

            type(error).__name__

        )

        raise HTTPException(

            status_code=503,

            detail="AI command processing failed"

        ) from None

    if request.save_history:

        try:

            save_conversation(

                user=user,

                command=request.command,

                response=response.message,

                application=response.application

            )

            response.history_saved = True

        except HTTPException:

            response.history_saved = False

    return response
@app.post("/api/v1/vision")
def vision(

    image: UploadFile = File(...),

    prompt: str = Form(
        "Describe this image"
    ),

    user: UserSession = Depends(get_current_user)

):

    rate_limit(user.user_id)

    if not prompt.strip() or len(prompt) > 2000:
        raise HTTPException(
            status_code=422,
            detail="Invalid image prompt"
        )

    try:

        image_bytes = image.file.read(
            5 * 1024 * 1024 + 1
        )

        if len(image_bytes) > 5 * 1024 * 1024:

            raise HTTPException(
                status_code=413,
                detail="Image exceeds 5 MB limit"
            )

        answer = analyze_image(
            image_bytes,
            prompt.strip()
        )

        return {
            "user_id": user.user_id,
            "message": answer
        }

    except HTTPException:
        raise

    except (ValueError, OSError):

        raise HTTPException(
            status_code=400,
            detail="Invalid or unsupported image"
        ) from None

    except Exception as error:

        logging.getLogger(__name__).warning(
            "Vision failed: %s",
            type(error).__name__
        )

        raise HTTPException(
            status_code=503,
            detail="Vision processing failed"
        ) from None

    finally:
        image.file.close() @app.get("/health")
def health():

    return {
        "status": "healthy",
        "application": "OmniAgent AI"
    }
register_gmail_routes(
    app,
    get_current_user,
    rate_limit
)