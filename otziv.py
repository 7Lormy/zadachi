def safe_get(obj, keys, fallback=None):
    cur = obj
    for k in keys:
        try:
            if isinstance(cur, dict):
                cur = cur[k]
            elif isinstance(cur, list):
                if isinstance(k, int) and 0 <= k < len(cur):
                    cur = cur[k]
                else:
                    return fallback
            else:
                return fallback
        except:
            return fallback
    return cur


def unique_by(items, key_func):
    viewed = set()
    out = []
    for x in items:
        tag = key_func(x)
        if tag not in viewed:
            viewed.add(tag)
            out.append(x)
    return out


def retry_backoff(tries=3, start_wait=1.0):
    def wrap(f):
        import time
        def inner(*a, **kw):
            err = None
            for i in range(tries):
                try:
                    return f(*a, **kw)
                except Exception as e:
                    err = e
                    if i < tries - 1:
                        pause = start_wait * (2 ** i)
                        time.sleep(pause)
            raise err

        return inner

    return wrap


class memoize:
    def __init__(self, limit=128):
        self.limit = limit
        self.storage = {}
        self.target = None

    def __call__(self, f):
        self.target = f

        def wrapped(*a, **kw):
            sig = (a, tuple(sorted(kw.items())))
            if sig in self.storage:
                return self.storage[sig]
            if len(self.storage) >= self.limit:
                first = next(iter(self.storage))
                del self.storage[first]
            res = self.target(*a, **kw)
            self.storage[sig] = res
            return res

        return wrapped

    def reset(self):
        self.storage.clear()


def flatten(data):
    flat = []
    for v in data:
        if isinstance(v, (list, tuple)) and not isinstance(v, (str, bytes)):
            flat.extend(flatten(v))
        else:
            flat.append(v)
    return flat