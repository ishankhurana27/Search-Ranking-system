from locust import HttpUser, task, between
import random

QUERIES = [
    "cheap phone",
    "apple phone",
    "budget electronics",
    "phone under budget",
    "electronics phone",
    "android phone",
    "samsung phone",
    "cheap iphone"
]

class SearchUser(HttpUser):
    wait_time = between(0.1, 0.5)

    @task
    def search(self):
        q = random.choice(QUERIES)
        self.client.get(
            "/search",
            params={
                "q": q,
                "k": 20,
                "user_id": f"user_{random.randint(1, 10000)}"
            }
        )
