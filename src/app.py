from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Optional, Union
import traceback
import jinja2
from db import PotStore

# Initialize template in case it's needed
environment = jinja2.Environment()
template = environment.from_string("Hello, {{ name }}!")


app = FastAPI(title="Money Pot Verifier API", description="API for verifying money pots")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler to provide better error messages"""
    error_detail = f"An error occurred: {str(exc)}\n{traceback.format_exc()}"
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "detail": error_detail},
    )


class PotRegistrationRequest(BaseModel):
    pot_id: int


class PotRegistrationResponse(BaseModel):
    pot_id: int
    character: str
    success: bool


class PotVerificationRequest(BaseModel):
    pot_id: int
    character: str


class PotVerificationResponse(BaseModel):
    pot_id: int
    valid: bool
    message: Optional[str] = None


@app.get("/")
async def root():
    message = "Money Pot Verifier API - Use /docs to see the API documentation"
    return {"message": message}


@app.post("/register", response_model=PotRegistrationResponse)
async def register_pot(req: Request, pot_request: PotRegistrationRequest):
    """
    Register a new pot ID and assign a UTF-8 character to it.
    The character is stored in the KV store.
    """
    env = req.scope["env"]

    # Get all available bindings for debugging
    print(f"Available env bindings: {dir(env)}")

    # Try to get the KV binding by name
    try:
        kv = env.DB_1P
    except AttributeError:
        # Try alternative naming conventions
        if hasattr(env, "db_1p"):
            kv = env.db_1p
        elif hasattr(env, "DB1P"):
            kv = env.DB1P
        else:
            # Fall back to indexed access if attribute access fails
            kv = env["DB_1P"] if "DB_1P" in dir(env) else None

    pot_store = PotStore(kv)  # Use the KV binding from wrangler.toml
    pot_id = pot_request.pot_id

    # Check if pot_id already exists
    existing_char = await pot_store.get(pot_id)
    if existing_char:
        return PotRegistrationResponse(
            pot_id=pot_id,
            character=existing_char,
            success=True
        )

    # Generate a single UTF-8 character
    character = await pot_store.generate_character(pot_id)

    # Store in KV
    success = await pot_store.put(pot_id, character)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to store pot ID")

    return PotRegistrationResponse(
        pot_id=pot_id,
        character=character,
        success=True
    )


@app.post("/verify", response_model=PotVerificationResponse)
async def verify_pot(req: Request, verification: PotVerificationRequest):
    """
    Verify that a pot ID matches the provided character.
    """
    env = req.scope["env"]

    # Get all available bindings for debugging
    print(f"Available env bindings: {dir(env)}")

    # Try to get the KV binding by name
    try:
        kv = env.DB_1P
    except AttributeError:
        # Try alternative naming conventions
        if hasattr(env, "db_1p"):
            kv = env.db_1p
        elif hasattr(env, "DB1P"):
            kv = env.DB1P
        else:
            # Fall back to indexed access if attribute access fails
            kv = env["DB_1P"] if "DB_1P" in dir(env) else None

    pot_store = PotStore(kv)  # Use the KV binding from wrangler.toml
    pot_id = verification.pot_id
    character = verification.character

    # Get the character from KV
    stored_character = await pot_store.get(pot_id)

    if not stored_character:
        return PotVerificationResponse(
            pot_id=pot_id,
            valid=False,
            message="Pot ID not found"
        )

    is_valid = stored_character == character
    message = "Valid pot ID and character" if is_valid else "Invalid character for pot ID"

    return PotVerificationResponse(
        pot_id=pot_id,
        valid=is_valid,
        message=message
    )


@app.get("/status")
async def status():
    """
    Get the status of the API service.
    """
    return {"status": "operational", "service": "money-pot-verifier"}


@app.get("/debug")
async def debug(req: Request):
    """
    Debug endpoint to check environment and KV bindings
    """
    env = req.scope["env"]
    env_info = {
        "available_bindings": list(dir(env)),
        "message": env.MESSAGE if hasattr(env, "MESSAGE") else None,
    }

    # Try different ways to access the KV binding
    binding_tests = {}

    for binding_name in ["DB_1P", "db_1p", "DB1P", "1p_DB", "1p_db"]:
        try:
            if hasattr(env, binding_name):
                binding_tests[binding_name] = {"exists": True, "access": "attr"}
            elif binding_name in dir(env):
                binding_tests[binding_name] = {"exists": True, "access": "index"}
            else:
                binding_tests[binding_name] = {"exists": False}
        except Exception as e:
            binding_tests[binding_name] = {"exists": False, "error": str(e)}

    env_info["binding_tests"] = binding_tests

    # Try to use our PotStore with the KV binding
    try:
        # Get KV binding with fallbacks
        try:
            kv = env.DB_1P
        except AttributeError:
            if hasattr(env, "db_1p"):
                kv = env.db_1p
            elif hasattr(env, "DB1P"):
                kv = env.DB1P
            else:
                # Fall back to indexed access
                kv = env["DB_1P"] if "DB_1P" in dir(env) else None

        env_info["kv_info"] = {
            "type": str(type(kv)) if kv is not None else "None",
            "dir": dir(kv) if kv is not None else []
        }

        if kv is not None:
            pot_store = PotStore(kv)
            # Try to access KV
            await pot_store.put(999, "T")
            stored_char = await pot_store.get(999)
            env_info["kv_test"] = {
                "success": True,
                "value": stored_char
            }
        else:
            env_info["kv_test"] = {
                "success": False,
                "error": "KV binding is None"
            }
    except Exception as e:
        env_info["kv_test"] = {
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }

    return env_info
