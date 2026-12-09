import argparse
import socket


def check_database(host, port, timeout):
    print(f"[SC-07] Checking database at {host}:{port}")

    try:
        with socket.create_connection((host, port), timeout=timeout):
            print("Database TCP port is reachable.")
    except OSError as error:
        print(f"Database TCP port is unavailable: {error}")


def check_connections(current, threshold):
    print("[SC-08] Checking database connections.")
    print(f"Current connections: {current}")
    print(f"Approved threshold: {threshold}")

    if current >= threshold:
        print("Connection count has reached the threshold.")
    else:
        print("Connection count is below the threshold.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Check database availability and connections"
    )
    parser.add_argument(
        "--incident",
        choices=["unreachable", "connections"],
        required=True
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=3306)
    parser.add_argument("--current", type=int, default=0)
    parser.add_argument("--threshold", type=int, required=True)

    args = parser.parse_args()

    if args.incident == "unreachable":
        check_database(args.host, args.port, timeout=5)
    else:
        check_connections(args.current, args.threshold)