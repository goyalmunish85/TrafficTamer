import asyncio
import random
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class Server:
    def __init__(self, name: str, capacity: int):
        self.name = name
        self.capacity = capacity
        self.active_connections = 0

    @property
    def cpu_load(self) -> float:
        return (
            (self.active_connections / self.capacity) * 100.0
            if self.capacity > 0
            else 100.0
        )

    async def process_request(self, request_id: int):
        if self.active_connections >= self.capacity:
            logger.error(
                f"Server {self.name} is at full capacity! Dropping request {request_id}."
            )
            return False

        self.active_connections += 1
        current_load = self.cpu_load

        logger.info(
            f"Request {request_id} routed to {self.name}. Active connections: {self.active_connections}. CPU Load: {current_load:.1f}%"
        )

        if current_load >= 90.0:
            logger.warning(
                f"ALERT: Server {self.name} is approaching 100% CPU load! Current load: {current_load:.1f}%"
            )

        try:
            # Simulate processing time between 0.1 and 1.5 seconds
            processing_time = random.uniform(0.1, 1.5)
            await asyncio.sleep(processing_time)
        finally:
            self.active_connections -= 1
            logger.info(
                f"Request {request_id} completed on {self.name}. Active connections: {self.active_connections}."
            )

        return True


class LoadBalancer:
    def __init__(self, servers: list[Server]):
        self.servers = servers

    def get_least_connections_server(self) -> Server:
        # Least connections algorithm
        # In case of ties, `min` returns the first one encountered, which is fine,
        # but to distribute strictly across zero connections we might want a random tie breaker,
        # but standard least connections usually picks the first or round-robin if tied.
        # This implementation is straightforward and correct.
        return min(self.servers, key=lambda s: s.active_connections)

    async def route_request(self, request_id: int):
        server = self.get_least_connections_server()
        await server.process_request(request_id)


async def simulate_client_requests(load_balancer: LoadBalancer, num_requests: int):
    tasks = []
    for i in range(1, num_requests + 1):
        # Add a slight random delay between incoming requests to simulate real-world traffic
        await asyncio.sleep(random.uniform(0.01, 0.1))
        task = asyncio.create_task(load_balancer.route_request(i))
        tasks.append(task)

    await asyncio.gather(*tasks)


async def main():
    # Create 3 backend servers with a capacity limit
    # We will use capacity 10 so 50 concurrent requests will push them close to limits
    # if processing times stack up.
    servers = [
        Server(name="Server-1", capacity=10),
        Server(name="Server-2", capacity=10),
        Server(name="Server-3", capacity=10),
    ]

    lb = LoadBalancer(servers)

    logger.info(
        "Starting Load Balancer simulation with 3 servers and 50 concurrent requests..."
    )
    await simulate_client_requests(lb, 50)
    logger.info("Simulation completed.")


if __name__ == "__main__":
    asyncio.run(main())
