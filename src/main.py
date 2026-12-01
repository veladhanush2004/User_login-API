import logging
import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from src.routers.router import router
from src.utils.custom_exception import AppException
from src.utils.error_codes import ErrorCode
from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="User Login API",
    description="Register and login with JWT authentication",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def _error_response(error_code: ErrorCode, message: str | None = None, details=None) -> JSONResponse:
    body = {
        "success": False,
        "error_code": error_code.code,
        "message": message or error_code.message,
    }
    if details:
        body["details"] = details
    return JSONResponse(status_code=error_code.http_status.value, content=body)

@app.exception_handler(AppException)
def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    logger.warning("%s | %s %s", exc.error_code.code, request.method, request.url.path)
    return _error_response(exc.error_code, exc.message, exc.details)


@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    details = [
        {"field": ".".join(str(part) for part in err["loc"] if part != "body"), "issue": err["msg"]}
        for err in exc.errors()
    ]
    return _error_response(ErrorCode.VALIDATION_ERROR, details=details)


@app.exception_handler(SQLAlchemyError)
def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    # Covers DB failures outside the router body, e.g. inside get_db.
    logger.exception("database error on %s %s", request.method, request.url.path)
    return _error_response(ErrorCode.DATABASE_ERROR)


@app.exception_handler(Exception)
def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("unhandled error on %s %s", request.method, request.url.path)
    return _error_response(ErrorCode.INTERNAL_SERVER_ERROR)


app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        reload_dirs=["src"],
    )