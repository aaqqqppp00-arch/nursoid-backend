from datetime import datetime, timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt

from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["auth"])

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    # For demonstration, we hardcode the admin credentials.
    # In a real application, you would hash passwords and verify against the DB.
    if form_data.username != "admin@depi.edu" or form_data.password != "admin123":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # We include "role": "admin" in the JWT payload for get_current_admin to validate
    access_token = create_access_token(
        data={"sub": form_data.username, "role": "admin"}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "email": form_data.username,
            "role": "admin"
        }
    }

from pydantic import BaseModel, EmailStr
from app.core.email import send_email
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Dummy DB for demonstration purposes since we don't have a User table yet
USERS_DB = {
    "admin@depi.edu": {
        "hashed_password": pwd_context.hash("admin123")
    }
}

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

def create_reset_token(email: str):
    expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode = {"sub": email, "exp": expire, "type": "reset"}
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def verify_reset_token(token: str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        if payload.get("type") != "reset":
            return None
        return payload.get("sub")
    except Exception:
        return None

@router.post("/forgot-password")
async def forgot_password(request: ForgotPasswordRequest):
    if request.email not in USERS_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="This email address is not registered in our system."
        )

    reset_token = create_reset_token(request.email)
    # Using Hash router in React
    reset_link = f"http://localhost:5173/#/reset-password?token={reset_token}"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Reset Your Password</title>
    </head>
    <body style="margin: 0; padding: 0; background-color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; -webkit-font-smoothing: antialiased;">
        <table width="100%" border="0" cellspacing="0" cellpadding="0" style="background-color: #f8fafc; padding: 40px 20px;">
            <tr>
                <td align="center">
                    <table width="100%" max-width="600" border="0" cellspacing="0" cellpadding="0" style="max-width: 600px; background-color: #ffffff; border-radius: 12px; border: 1px solid #e2e8f0; overflow: hidden; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);">
                        <!-- Header -->
                        <tr>
                            <td align="center" style="background-color: #0f172a; padding: 30px 20px;">
                                <!-- Placeholder for Logo -->
                                <img src="https://via.placeholder.com/150x40/0f172a/ffffff?text=NURSOID" alt="Nursoid Logo" width="150" style="display: block; border: 0; margin-bottom: 0;">
                            </td>
                        </tr>
                        
                        <!-- Body -->
                        <tr>
                            <td style="padding: 40px 30px;">
                                <h1 style="margin: 0 0 20px 0; font-size: 24px; color: #0f172a; font-weight: 600;">Password Reset Request</h1>
                                <p style="margin: 0 0 20px 0; font-size: 16px; line-height: 24px; color: #475569;">
                                    Hello,<br><br>
                                    We received a request to reset your <strong>Nursoid</strong> account password. If you didn't make this request, you can safely ignore this email.
                                </p>
                                
                                <!-- CTA Button -->
                                <table width="100%" border="0" cellspacing="0" cellpadding="0" style="margin: 30px 0;">
                                    <tr>
                                        <td align="center">
                                            <a href="{reset_link}" style="display: inline-block; padding: 14px 32px; background-color: #3b82f6; color: #ffffff; text-decoration: none; font-size: 16px; font-weight: 600; border-radius: 8px;">Reset Password</a>
                                        </td>
                                    </tr>
                                </table>
                                
                                <!-- Fallback Link -->
                                <p style="margin: 0 0 10px 0; font-size: 14px; color: #64748b;">Or copy and paste this link into your browser:</p>
                                <p style="margin: 0; font-size: 14px; word-break: break-all;">
                                    <a href="{reset_link}" style="color: #3b82f6; text-decoration: underline;">{reset_link}</a>
                                </p>
                            </td>
                        </tr>
                        
                        <!-- Footer -->
                        <tr>
                            <td align="center" style="background-color: #f1f5f9; padding: 24px 30px; border-top: 1px solid #e2e8f0;">
                                <p style="margin: 0 0 10px 0; font-size: 13px; color: #64748b;">
                                    © 2026 Nursoid Educational Management. All rights reserved.
                                </p>
                                <p style="margin: 0; font-size: 13px; color: #94a3b8;">
                                    This link expires in 15 minutes.
                                </p>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """
    
    success = await send_email(
        to_email=request.email,
        subject="Reset Your DEPI SMS Password",
        html_content=html_content
    )
    
    if not success:
        # We don't expose email service failures to the user, just print to logs
        print(f"Failed to send email to {request.email}")
        
    return {"message": "Password reset email sent successfully"}

@router.post("/reset-password")
async def reset_password(request: ResetPasswordRequest):
    email = verify_reset_token(request.token)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )
    
    if email not in USERS_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User no longer exists"
        )
        
    if len(request.new_password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long"
        )
        
    # Update password in DB
    USERS_DB[email]["hashed_password"] = pwd_context.hash(request.new_password)
    
    return {"message": "Password successfully reset"}

