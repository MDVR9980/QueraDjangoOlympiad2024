import time
from functools import lru_cache, wraps


def conditional_cache(
    expiry, condition=lambda *a, **k: True, max_size=5, strategy="ttl"
):
    """
    Cache decorator with features:
      - Conditional caching
      - LRU size limit
      - Expiration strategies:
          "ttl"     : fixed expiration (Time To Live)
          "sliding" : reset expiration after each use
          "idle"    : remove item if not used for X seconds
    """

    def decorator(func):
        # Use built-in lru_cache for LRU management
        cached_func = lru_cache(maxsize=max_size)(func)
        # Store timestamps for expiration handling
        timestamps = {}

        @wraps(func)
        def wrapper(*args, **kwargs):
            # If condition is False -> skip caching
            if not condition(*args, **kwargs):
                return func(*args, **kwargs)

            key = (args, tuple(sorted(kwargs.items())))
            now = time.time()

            # Expiration check
            if key in timestamps:
                age = now - timestamps[key]
                if strategy == "ttl" and age > expiry:
                    cached_func.cache_clear()
                    timestamps.clear()
                elif strategy == "idle" and age > expiry:
                    cached_func.cache_clear()
                    timestamps.clear()

            # Execute or get from cache
            result = cached_func(*args, **kwargs)

            # Update timestamps depending on strategy
            if strategy == "sliding":
                timestamps[key] = time.time()  # Reset on access
            else:
                timestamps[key] = now

            return result

        # --- Cache management methods ---
        def clear_cache():
            """Clear the entire cache"""
            cached_func.cache_clear()
            timestamps.clear()

        def invalidate(*args, **kwargs):
            """Remove a single key from cache"""
            key = (args, tuple(sorted(kwargs.items())))
            if key in timestamps:
                del timestamps[key]
                cached_func.cache_clear()  # No per-key removal in lru_cache

        wrapper.clear_cache = clear_cache
        wrapper.invalidate = invalidate
        wrapper.cache_info = cached_func.cache_info

        return wrapper

    return decorator


# ------------------ Example Functions ------------------


def is_positive(x):
    return x > 0


@conditional_cache(expiry=5, condition=is_positive, max_size=3, strategy="ttl")
def compute_square_ttl(x):
    print(f"[TTL] Computing square of {x}")
    return x * x


@conditional_cache(expiry=5, condition=is_positive, max_size=3, strategy="sliding")
def compute_square_sliding(x):
    print(f"[SLIDING] Computing square of {x}")
    return x * x


@conditional_cache(expiry=5, condition=is_positive, max_size=3, strategy="idle")
def compute_square_idle(x):
    print(f"[IDLE] Computing square of {x}")
    return x * x


# ------------------ Run Demonstration ------------------
if __name__ == "__main__":

    print("=== TTL Strategy ===")
    print(compute_square_ttl(2))  # Computed
    time.sleep(3)
    print(compute_square_ttl(2))  # From cache
    time.sleep(3)
    print(compute_square_ttl(2))  # Expired -> recomputed

    print("\n=== Sliding Strategy ===")
    print(compute_square_sliding(3))  # Computed
    time.sleep(3)
    print(compute_square_sliding(3))  # From cache (expiration reset)
    time.sleep(3)
    print(compute_square_sliding(3))  # Still cached, because expiration was reset

    print("\n=== Idle Strategy ===")
    print(compute_square_idle(4))  # Computed
    time.sleep(3)
    print(compute_square_idle(4))  # From cache (recently used)
    time.sleep(6)
    print(compute_square_idle(4))  # Expired due to idle timeout
