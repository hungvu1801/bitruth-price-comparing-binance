import sys
from src.main import main
from src.utils import clear_console

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Start the Multi Exchange Price Monitor")
    parser.add_argument(
        "-p", "--pairs",
        nargs="+",
        help="List of pairs to monitor in the format 'SYMBOL:EXCHANGE_1:EXCHANGE_2'. Example: BTC:binance:bitruth ETH:binance:blockfin"
    )
    parser.add_argument(
        "-port", "--port",
        type=int,
        default=8050,
        help="Port on Dash app (default: 8050)"
    )
    args = parser.parse_args()
    # print(args) # Namespace
    try:
        # clear_console()
        main(pairs=args.pairs, port=args.port)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Error in main execution: {e}")
        sys.exit(1)