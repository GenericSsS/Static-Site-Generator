from generator import generate_pages_recursive, migrate


def main():
    migrate("static", "public")
    generate_pages_recursive("content", "template.html", "public")


if __name__ == "__main__":
    main()
