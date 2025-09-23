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
                    # Fixed TTL expiration
                    cached_func.cache_clear()
                    timestamps.clear()
                elif strategy == "idle" and age > expiry:
                    # Idle expiration (not accessed for too long)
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
                # lru_cache does not support deleting a single key directly,
                # so we must clear the entire cache
                cached_func.cache_clear()

        # Attach methods to wrapper
        wrapper.clear_cache = clear_cache
        wrapper.invalidate = invalidate
        wrapper.cache_info = cached_func.cache_info

        return wrapper

    return decorator


# ------------------ Example Usage ------------------


def is_positive(x):
    return x > 0


@conditional_cache(expiry=5, condition=is_positive, max_size=3, strategy="ttl")
def compute_square(x):
    print(f"Computing square of {x}")
    return x * x


if __name__ == "__main__":
    print(compute_square(3))  # Computed
    print(compute_square(3))  # From cache
    time.sleep(6)
    print(compute_square(3))  # Expired -> recomputed
    print(compute_square(-5))  # Not cached because condition is False

    print("--- Cache Info ---")
    print(compute_square.cache_info())

    print("--- Clear Cache ---")
    compute_square.clear_cache()
    print(compute_square.cache_info())

    print("--- Invalidate Single Key ---")
    compute_square(4)
    compute_square.invalidate(4)
    print(compute_square.cache_info())

# exmp 1:
# @conditional_cache(expiry=5, condition=is_positive, max_size=3, strategy="ttl")
# def compute_square_ttl(x):
#     print(f"[TTL] Computing square of {x}")
#     return x * x


# print("=== TTL Strategy ===")
# print(compute_square_ttl(2))  # Computed
# time.sleep(3)
# print(compute_square_ttl(2))  # From cache (still valid)
# time.sleep(3)
# print(compute_square_ttl(2))  # Expired -> recomputed


# exmp 2:
@conditional_cache(expiry=5, condition=is_positive, max_size=3, strategy="sliding")
def compute_square_sliding(x):
    print(f"[SLIDING] Computing square of {x}")
    return x * x


print("\n=== Sliding Strategy ===")
print(compute_square_sliding(3))  # Computed
time.sleep(3)
print(compute_square_sliding(3))  # From cache (expiration extended)
time.sleep(3)
print(compute_square_sliding(3))  # Still from cache because timer reset on last use


# exmp 3:
@conditional_cache(expiry=5, condition=is_positive, max_size=3, strategy="idle")
def compute_square_idle(x):
    print(f"[IDLE] Computing square of {x}")
    return x * x


print("\n=== Idle Strategy ===")
print(compute_square_idle(4))  # Computed
time.sleep(3)
print(compute_square_idle(4))  # From cache (recently used)
time.sleep(6)
print(compute_square_idle(4))  # Expired because not used for 5s
