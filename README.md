# Mime2html - Parser facilement un fichier MIME contenant une page web statique

mime2html.py est un script python, un outil en ligne de commande permettant de parser un fichier MIME en plusieurs fichiers.

Le script a ete *specialement ecrit pour un fichier MIME contenant une page web statique* (html, css, image, etc) mais il peut aussi fonctionner sur d'autres fichiers MIME.

Le script contient plusieurs fonctionnalites, pour les savoir, utiliser l'option **-h** ou **--help**.
```
    $ py mime2html.py -h
```

### Output:
```
usage: mime2html.py [-h] [-v] [-n] [-r] path [path ...]

Extact all files in a MIME file.

positional arguments:
  path             the path of a MIME file.

options:
  -h, --help       show this help message and exit
  -v, --verbose    print the action in verbose
  -n, --nadd_css   Don't add all css link in the html file.
  -r, --recursive  Do an recursive operation if the input is a directory.

```