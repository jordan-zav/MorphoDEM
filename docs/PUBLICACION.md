# Publicación de MorphoDEM

Construya desde el commit revisado en una copia limpia. Compruebe la versión en pymorphodem/_version.py y qgis_plugin/metadata.txt, actualice CHANGELOG.md y ejecute la suite completa.

## Ensayo en TestPyPI

Use una carpeta dist vacía. Cree una cuenta en TestPyPI e introduzca su token cuando Twine lo solicite. Tras la carga, instale NumPy desde PyPI en un entorno nuevo y descargue solo MorphoDEM desde TestPyPI. Ejecute las comprobaciones fuera del repositorio.

    python -m pip install build "twine>=6.1"
    python -m build
    python -m twine check --strict dist/*
    python -m twine upload --repository testpypi dist/*

    python -m pip install numpy
    python -m pip install --no-deps --index-url https://test.pypi.org/simple/ morphodem==1.1.0
    python -c "import pymorphodem; print(pymorphodem.__version__)"
    morphodem --help

## Publicación en producción

Para la primera versión, registre un Trusted Publisher pendiente para morphodem en los ajustes de publicación de la cuenta PyPI. En proyectos existentes, use Publishing en el proyecto. Indique el propietario jordan-zav, el repositorio MorphoDEM, el archivo publish.yml y el entorno pypi. Cree el entorno homónimo en GitHub y configure las aprobaciones de publicación.

Tras verificar TestPyPI, etiquete el mismo commit revisado con v1.1.0 y publique una release de GitHub para esa etiqueta. La release publicada activa la construcción, la comprobación de la etiqueta y la carga mediante OIDC. Verifique la versión, las imágenes y las descargas en PyPI.

[TestPyPI](https://packaging.python.org/en/latest/guides/using-testpypi/) · [Trusted Publishing](https://docs.pypi.org/trusted-publishers/)
