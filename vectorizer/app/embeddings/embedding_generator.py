import hashlib
from typing import Union, List

def generate_embedding(content: Union[str, List[str]]) -> Union[List[float], List[List[float]]]:
    """Generate deterministic mock embeddings from text."""
    def _generate_single(text: str, size: int = 384) -> List[float]:
        hash_obj = hashlib.sha256(text.encode())
        hash_bytes = hash_obj.digest()
        extended = hash_bytes * (size // len(hash_bytes) + 1)
        extended = extended[:size]
        embedding = [(b / 127.5) - 1.0 for b in extended]
        return embedding

    if isinstance(content, str):
        return _generate_single(content)
    elif isinstance(content, list):
        return [_generate_single(text) for text in content]
    else:
        raise ValueError("Content must be either a string or a list of strings")
