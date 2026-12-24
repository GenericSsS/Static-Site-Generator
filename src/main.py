import sys

from generator import generate_pages_recursive, migrate


def main():
    basepath = sys.argv[1] if len(sys.argv) != 0 else "/"
    migrate("static", "docs")
    generate_pages_recursive("content", "template.html", "docs", basepath)


if __name__ == "__main__":
    main()
