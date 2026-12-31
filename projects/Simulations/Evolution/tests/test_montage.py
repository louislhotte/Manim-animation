import tarfile
from io import BytesIO

import pytest
from montage import unpack_modules


def archive(name, kind=tarfile.REGTYPE):
    stream = BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as tar:
        member = tarfile.TarInfo(name)
        member.type = kind
        if member.isfile():
            member.size = 3
            tar.addfile(member, BytesIO(b"x=1"))
        else:
            member.linkname = "../escape.py"
            tar.addfile(member)
    return stream.getvalue()


def test_original_render_accepts_flat_python_package(tmp_path):
    unpack_modules(archive("evolution/trial.py"), tmp_path)
    assert (tmp_path / "evolution" / "trial.py").read_text() == "x=1"


@pytest.mark.parametrize(
    ("path", "kind"),
    [
        ("evolution/../escape.py", tarfile.REGTYPE),
        ("/evolution/escape.py", tarfile.REGTYPE),
        ("evolution/link.py", tarfile.SYMTYPE),
        ("evolution/link.py", tarfile.LNKTYPE),
    ],
)
def test_original_render_rejects_traversal_and_links(tmp_path, path, kind):
    with pytest.raises(ValueError, match="Unexpected replay source"):
        unpack_modules(archive(path, kind), tmp_path)
    assert not list((tmp_path / "evolution").iterdir())
    assert not (tmp_path / "escape.py").exists()
