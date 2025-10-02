class PotStore:
    """
    Class-based KV-backed store for mapping pot_id to UTF-8 characters.
    This class provides an abstraction over the Cloudflare KV namespace operations.
    """
    # Prefix for KV keys to avoid collisions
    PREFIX = "pot:"

    def __init__(self, kv):
        """
        Initialize the PotStore with a KV namespace

        Args:
            kv: The Cloudflare KV namespace binding
        """
        self.kv = kv

    @staticmethod
    def key(pot_id: int) -> str:
        """
        Generate a KV key for a pot_id

        Args:
            pot_id: The pot ID to generate a key for

        Returns:
            str: The KV key for the pot_id
        """
        return f"{PotStore.PREFIX}{pot_id}"

    async def get(self, pot_id: int) -> str:
        """
        Get the UTF-8 character associated with a pot_id

        Args:
            pot_id: The pot ID to look up

        Returns:
            str: The UTF-8 character associated with the pot_id or None if not found
        """
        try:
            # Check if kv is valid
            if self.kv is None:
                print("KV binding is None!")
                return None

            # Print KV binding type for debugging
            print(f"KV type: {type(self.kv)}")
            print(f"KV dir: {dir(self.kv)}")

            # Try to get the value
            result = await self.kv.get(PotStore.key(pot_id))
            print(f"KV get result: {result}")
            return result
        except Exception as e:
            print(f"KV get exception: {str(e)}")
            import traceback
            print(traceback.format_exc())
            return None

    async def put(self, pot_id: int, character: str) -> bool:
        """
        Store a mapping from pot_id to a UTF-8 character

        Args:
            pot_id: The pot ID to store
            character: The UTF-8 character to associate with the pot_id

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Check if kv is valid
            if self.kv is None:
                print("KV binding is None!")
                return False

            # Print KV binding type for debugging
            print(f"KV type: {type(self.kv)}")
            print(f"KV dir: {dir(self.kv)}")

            # Try to put the value
            key = PotStore.key(pot_id)
            print(f"Putting {character} at key {key}")
            await self.kv.put(key, character)
            return True
        except Exception as e:
            print(f"KV put exception: {str(e)}")
            import traceback
            print(traceback.format_exc())
            return False

    async def delete(self, pot_id: int) -> bool:
        """
        Delete a pot_id mapping

        Args:
            pot_id: The pot ID to delete

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            await self.kv.delete(PotStore.key(pot_id))
            return True
        except Exception:
            return False

    async def generate_character(self, pot_id: int) -> str:
        """
        Generate a UTF-8 character for a pot_id
        This is a simple implementation that maps pot_id to letters A-Z

        Args:
            pot_id: The pot ID to generate a character for

        Returns:
            str: A UTF-8 character
        """
        return chr(ord('A') + (pot_id % 26))