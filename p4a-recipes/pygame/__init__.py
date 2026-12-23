from pathlib import Path
from pythonforandroid.recipes.pygame import Pygame2Recipe

class Pygame261Recipe(Pygame2Recipe):
    version = "2.6.1"
    url = "https://github.com/pygame/pygame/archive/{version}.tar.gz"
    hostpython_prerequisites = ["setuptools", "cython==3.0.11"]

    def prebuild_arch(self, arch):
        super().prebuild_arch(arch)

        setup = Path(self.get_build_dir(arch.arch)) / "Setup"

        if not setup.exists():
            raise RuntimeError("Fichier Setup introuvable : " + str(setup))

        content = setup.read_text()

        old = (
            "surface src_c/surface.c "
            "src_c/alphablit.c src_c/surface_fill.c"
        )

        new = (
            "surface src_c/simd_blitters_sse2.c "
            "src_c/simd_blitters_avx2.c "
            "src_c/surface.c src_c/alphablit.c src_c/surface_fill.c"
        )

        if new in content:
            print("CORRECTION SIMD DEJA PRESENTE")
        elif old in content:
            content = content.replace(old, new, 1)
            setup.write_text(content)
            print("CORRECTION SIMD APPLIQUEE")
        else:
            raise RuntimeError(
                "Configuration surface inattendue : "
                + repr([line for line in content.splitlines()
                        if line.startswith("surface ")])
            )

recipe = Pygame261Recipe()
