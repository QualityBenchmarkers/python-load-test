import asyncio
import time
import httpx

# Configuration
# DOMAIN = "https://cati.behinekavan.com:64941"
DOMAIN = "https://localhost:5001"
# DOMAIN = "https://localhost:44368"
API_URL = DOMAIN + "/api/v1/projects/TestConnectionPoolExaustion"
TOTAL_REQUESTS = 300
CONCURRENT_REQUESTS = 10
POST_DATA = {"cacheId": "71383a8b-61d0-4212-b5cb-dc42329e64c5"}  # Replace with your actual payload
# POST_DATA = {"username": "1499", "password": "reza123581321"}  # Replace with your actual payload
HEADERS = {
    "Content-Type": "application/json",
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJodHRwOi8vc2NoZW1hcy54bWxzb2FwLm9yZy93cy8yMDA1LzA1L2lkZW50aXR5L2NsYWltcy9uYW1laWRlbnRpZmllciI6ItmF2YfYs9inINio24zaqSDYrtix2KfYs9in2YbbjCIsImh0dHA6Ly9zY2hlbWFzLm1pY3Jvc29mdC5jb20vd3MvMjAwOC8wNi9pZGVudGl0eS9jbGFpbXMvcm9sZSI6IjIiLCJJcCI6IiIsIlVzZXJOYW1lIjoiMTAwNSIsIkNvbXB1dGVyTmFtZSI6IiIsIkZ1bGxOYW1lIjoi2YXZh9iz2Kcg2KjbjNqpINiu2LHYp9iz2KfZhtuMIiwiUGVyc29uSWQiOiIzMDAxOSIsIlVzZXJJZCI6IjMwMDE3IiwiUm9sZU5hbWUiOiJPcGVyYXRvciIsIlJvbGVDYXB0aW9uIjoi2b7Ysdiz2LTar9ixIiwiUm9sZUlkIjoiMiIsIlBlcnNvblJvbGVJZCI6IjMwMDE5IiwiZXhwIjoxNzU5OTU3NjI4LCJpc3MiOiJDQ01TQVBJT1BFUkFUT1JTIiwiYXVkIjoiQ0NNU0FQSU9QRVJBVE9SUyJ9.0dShTLgW_QqWSs6v3Lq9bACRhUCh0NN2Sezroh7ezI0"
}

# Stats
success_count = 0
fail_count = 0
response_times = []

semaphore = asyncio.Semaphore(CONCURRENT_REQUESTS)

async def send_post_request(client):
    global success_count, fail_count
    async with semaphore:
        start_time = time.perf_counter()
        try:
            response = await client.post(API_URL, json=POST_DATA, headers=HEADERS)
            response.raise_for_status()
            success_count += 1
        except Exception as e:
            print(e)
            fail_count += 1
        else:
            elapsed = time.perf_counter() - start_time
            response_times.append(elapsed)


async def run_load_test():
    async with httpx.AsyncClient(timeout=10, verify=False) as client:
        tasks = [send_post_request(client) for _ in range(TOTAL_REQUESTS)]
        start = time.perf_counter()
        await asyncio.gather(*tasks)
        duration = time.perf_counter() - start
        return duration



if __name__ == "__main__":
    total_time = asyncio.run(run_load_test())
    total_requests = success_count + fail_count
    rps = total_requests / total_time

    print(f"Total Requests: {total_requests}")
    print(f"Success: {success_count}, Failures: {fail_count}")
    print(f"Total Time: {total_time:.2f} seconds")
    print(f"Requests Per Second (RPS): {rps:.2f}")
    if response_times:
        print(f"Average Response Time: {sum(response_times)/len(response_times):.4f} sec")
