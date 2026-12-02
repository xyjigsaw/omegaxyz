"""Finalize only the verified master revision, without replaying old source changes."""
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from archive_posts import archive_posts


STATE = ("feed-state.json", "media-cdn.json", "discussion-state.json")


def git(*args, root=None, check=True):
    return subprocess.run(["git", *args], cwd=root, text=True, capture_output=True, check=check)


def remote_tip(root):
    git("fetch", "--quiet", "--no-tags", "origin", "refs/heads/master", root=root)
    return git("rev-parse", "FETCH_HEAD", root=root).stdout.strip()


def disposition(root, source, tip):
    if git("merge-base", "--is-ancestor", source, tip, root=root, check=False).returncode:
        return "superseded"
    receipts = git("log", "--format=%(trailers:key=Published-source,valueonly)", source + ".." + tip, root=root).stdout
    if source in receipts.splitlines():
        return "finalized"
    changed = git("diff", "--name-only", source, tip, root=root).stdout.splitlines()
    return "ready" if all(p == "README.md" for p in changed) else "superseded"


def finalize(root, source, bundle):
    for attempt in range(3):
        tip = remote_tip(root)
        status = disposition(root, source, tip)
        if status != "ready":
            print("No writeback:", status)
            return
        with TemporaryDirectory() as tmp:
            tree = Path(tmp) / "verified"
            git("worktree", "add", "--quiet", "--detach", str(tree), tip, root=root)
            try:
                archive_posts(tree / "content/posts")
                for name in STATE:
                    shutil.copyfile(bundle / name, tree / "data" / name)
                git("add", "-A", "--", "content/posts", *("data/" + n for n in STATE), root=tree)
                if not git("diff", "--cached", "--quiet", root=tree, check=False).returncode:
                    print("Publishing state already matches the release")
                    return
                git("-c", "user.name=github-actions[bot]", "-c",
                    "user.email=41898282+github-actions[bot]@users.noreply.github.com",
                    "commit", "-qm", "Archive verified publishing state [skip ci]", "-m",
                    "Published-source: " + source, root=tree)
                result = git("push", "origin", "HEAD:refs/heads/master", root=tree, check=False)
                if not result.returncode:
                    print("Archived verified release", source)
                    return
            finally:
                git("worktree", "remove", "--force", str(tree), root=root)
        if remote_tip(root) == tip or attempt == 2:
            raise RuntimeError("Could not push verified publishing state: " + result.stderr)


if __name__ == "__main__":
    mode, source, *args = sys.argv[1:]
    root = Path.cwd()
    if mode == "status":
        print(disposition(root, source, remote_tip(root)))
    elif mode == "finalize":
        finalize(root, source, Path(args[0]))
    else:
        raise SystemExit("Expected status or finalize")
