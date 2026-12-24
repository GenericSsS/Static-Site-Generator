import os
import re
import shutil
from pathlib import Path

from markdown_refactor import markdown_to_html_node


def migrate(source, destination):
    try:
        shutil.rmtree(destination)
    except:
        pass
    os.mkdir(destination)
    recursive_migrate(os.listdir(source), source, f"{destination}/")


def recursive_migrate(files, source, destination):
    for file in files:
        file_path = os.path.join(source, file)
        if os.path.isdir(file_path):
            recursive_migrate(
                os.listdir(file_path),
                file_path,
                f"{os.path.join(destination, file)}/",
            )
        else:
            os.makedirs(destination, exist_ok=True)
            shutil.copy(file_path, destination)


def extract_title(markdown):
    title = re.search(r"(?<!#)# (.*)", markdown)
    if title:
        return title.group(1)
    raise ValueError("No title!")


def generate_pages_recursive(dir_path_content, template_path, dest_dir_path, basepath):
    for thing in os.listdir(dir_path_content):
        if os.path.isfile(os.path.join(dir_path_content, thing)):
            generate_page(
                os.path.join(dir_path_content, thing),
                template_path,
                str(Path(os.path.join(dest_dir_path, thing)).with_suffix(".html")),
                basepath,
            )
        else:
            generate_pages_recursive(
                os.path.join(dir_path_content, thing),
                template_path,
                os.path.join(dest_dir_path, thing),
                basepath,
            )


def generate_page(from_path, template_path, dest_path, basepath):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    if not os.path.exists(dest_path):
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    with open(from_path) as f, open(template_path) as t, open(dest_path, "w") as file:
        markdown = f.read()
        file.write(
            t.read()
            .replace("{{ Title }}", extract_title(markdown))
            .replace("{{ Content }}", markdown_to_html_node(markdown).to_html())
            .replace('href="/', f'href"={basepath}')
            .replace('src="/', f'src"={basepath}')
        )
