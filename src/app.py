from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
from typing import Dict, Optional, Union


app = FastAPI(title="Money Pot Verifier API", description="API for verifying money pots")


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
    pot_id = pot_request.pot_id

    # Check if pot_id already exists
    existing_char = await env["1p_DB"].get(str(pot_id))
    if existing_char:
        return PotRegistrationResponse(
            pot_id=pot_id,
            character=existing_char,
            success=True
        )

    # Generate a single UTF-8 character (using a simple mapping for demo)
    # In a real implementation, you might want a more sophisticated mapping
    character = chr(ord('A') + (pot_id % 26))

    # Store in KV
    await env["1p_DB"].put(str(pot_id), character)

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
    pot_id = verification.pot_id
    character = verification.character

    # Get the character from KV
    stored_character = await env["1p_DB"].get(str(pot_id))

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
