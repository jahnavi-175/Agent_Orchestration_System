import sys

from orchestrator import Orchestrator


def main():
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        topic = input("What topic should I research? ")

    orchestrator = Orchestrator(verbose=True)
    result = orchestrator.run(topic)

    print("\n" + "=" * 50)
    print("DONE:", result)


if __name__ == "__main__":
    main()
