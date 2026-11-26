"""Support ``python -m md2gzh`` as well as the installed console script."""

from .cli import main

raise SystemExit(main())
