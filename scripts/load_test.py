import requests
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import time


def worker(url, session):
    try:
        r = session.get(url, timeout=5)
        return r.status_code
    except Exception as e:
        return f"ERR:{e}"


def run(url, total, concurrency):
    results = []
    start = time.time()
    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        import requests
        session = requests.Session()
        futures = [ex.submit(worker, url, session) for _ in range(total)]
        for f in as_completed(futures):
            results.append(f.result())
    duration = time.time() - start
    ok = sum(1 for r in results if r == 200)
    errs = [r for r in results if r != 200]
    print(f"Requests: {total}, Concurrency: {concurrency}, Duration: {duration:.2f}s")
    print(f"200 OK: {ok}")
    print(f"Errors/Other: {len(errs)}")
    if errs:
        print("Muestra de errores/estados:", errs[:10])


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--url', required=True, help='URL to test (e.g. http://localhost/status)')
    p.add_argument('--requests', type=int, default=100, help='Total number of requests')
    p.add_argument('--concurrency', type=int, default=10, help='Concurrency level')
    args = p.parse_args()
    run(args.url, args.requests, args.concurrency)
