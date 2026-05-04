# auth.py
# Handles all Supabase authentication operations

import os
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

# initialize Supabase client
supabase = create_client(
    os.environ.get("SUPABASE_URL"),
    os.environ.get("SUPABASE_PUBLISHABLE_KEY")
)


def signup_user(email, password):
    try:
        response = supabase.auth.sign_up({
            "email": email,
            "password": password
        })
        if response.user:
            return {"success": True, "user": response.user}
        return {"success": False, "error": "Signup failed. Please try again."}
    except Exception as e:
        return {"success": False, "error": str(e)}


def login_user(email, password):
    try:
        response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })
        if response.user:
            # check if user has saved API key
            api_key_response = supabase.table("user_api_keys").select("api_key").eq("user_id", response.user.id).execute()
            has_api_key = len(api_key_response.data) > 0
            api_key = api_key_response.data[0]["api_key"] if has_api_key else None
            return {
                "success": True,
                "user": response.user,
                "has_api_key": has_api_key,
                "api_key": api_key
            }
        return {"success": False, "error": "Invalid email or password."}
    except Exception as e:
        return {"success": False, "error": str(e)}


def logout_user():
    try:
        supabase.auth.sign_out()
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}


def save_api_key(user_id, api_key):
    try:
        # check if key already exists
        existing = supabase.table("user_api_keys").select("user_id").eq("user_id", user_id).execute()
        if len(existing.data) > 0:
            # update existing key
            supabase.table("user_api_keys").update({"api_key": api_key}).eq("user_id", user_id).execute()
        else:
            # insert new key
            supabase.table("user_api_keys").insert({"user_id": user_id, "api_key": api_key}).execute()
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}