from fastapi import HTTPException


def reject(code: str, status: int = 409) -> HTTPException:
    return HTTPException(status, detail=code)
