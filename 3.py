import time
from collections import OrderedDict
from threading import Lock


def conditional_cache(expiry, condition, max_size=5):
    def decorator(func):
        cache = OrderedDict()
        lock = Lock()

        def wrapper(*args, **kwargs):
            if not condition(*args, **kwargs):
                return

            key = (args, tuple(sorted(kwargs.items())))

            with lock:
                if key in cache:
                    result, timestamp = cache[key]
                    if time.time() - timestamp < expiry:
                        cache.move_to_end(key)
                        return result

                if len(cache) >= max_size:
                    cache.popitem(last=False)

                result = func(*args, **kwargs)
                cache[key] = (result, time.time())

            return result

        return wrapper

    return decorator


def is_positive(x):
    return x > 0


@conditional_cache(expiry=5, condition=is_positive)
def compute_square(x):
    print(f"Computing square of {x}")
    return x * x


print(compute_square(3))
time.sleep(2)
print(compute_square(3))
time.sleep(4)
print(compute_square(3))
print(compute_square(-3))
