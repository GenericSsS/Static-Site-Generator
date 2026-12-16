import os
import shutil


def migrate(source, destination):
    shutil.rmtree(destination)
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
