from generator import generate_page, migrate


def main():
    migrate("static", "public")
    generate_page("content/index.md", "template.html", "public/index.html")


if __name__ == "__main__":
    main()
