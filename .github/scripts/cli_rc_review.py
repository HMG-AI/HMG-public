"""Verify the PR and owner review of one signed preview. Never publish."""

import json
import os
import subprocess
import sys

from cli_rc_contract import REPOSITORY, TAG, canonical, parse, require, sha, verify_promotion

OWNER = 268835072
ENVIRONMENT = "hmg-cli-rc-owner"
ENV_ID = 32408834592
LATEST = 356047765


def api(path):
    return json.loads(subprocess.check_output(["gh", "api", f"repos/{REPOSITORY}/{path}"]))


def git(*args, data=None):
    return subprocess.check_output(["git", *args], input=data)


def check_pr(pulls, reviews, commit):
    pr, = pulls
    require(pr["merged_at"] and pr["merge_commit_sha"] == commit and
            pr["base"]["repo"]["full_name"] == pr["head"]["repo"]["full_name"] == REPOSITORY
            and pr["base"]["ref"] == "main" and pr["head"]["ref"] == f"release/hmg-public/{TAG}",
            "expected one merged promotion PR")
    latest = {}
    require(len(reviews) < 100, "truncated review history")
    for item in reviews:
        who = item["user"]
        if (who["id"] != pr["user"]["id"] and who["type"] == "User"
                and item["author_association"] in {"MEMBER", "OWNER", "COLLABORATOR"}
                and item["state"] in {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}):
            latest[who["id"]] = item
    require(any(item["state"] == "APPROVED" and item["commit_id"] == pr["head"]["sha"]
                for item in latest.values()), "independent human approval on final PR head")
    require(not any(item["state"] == "CHANGES_REQUESTED" for item in latest.values()),
            "outstanding review changes")


def check_owner(history, ticket):
    review, = history
    environment, = review["environments"]
    require(review["state"] == "approved" and review["user"]["id"] == OWNER and
            review["user"]["type"] == "User" and environment["id"] == ENV_ID and
            environment["name"] == ENVIRONMENT and review["comment"] == "approve " + ticket,
            "explicit owner approval for this run and candidate required")


def main(stage):
    env = os.environ
    commit, run = env["GITHUB_SHA"], env["GITHUB_RUN_ID"]
    require(env["GITHUB_REPOSITORY"] == REPOSITORY and env["GITHUB_REF"] == "refs/heads/main"
            and env["GITHUB_EVENT_NAME"] == "workflow_dispatch" and env["GITHUB_RUN_ATTEMPT"] == "1"
            and env["GITHUB_REF_PROTECTED"] == "true", "protected main and fresh manual run only")
    require(env["GITHUB_ACTOR_ID"] == str(OWNER), "owner dispatch required")
    require(git("rev-parse", "HEAD").decode().strip() == commit ==
            api("git/ref/heads/main")["object"]["sha"], "public main has moved")
    require(not api("git/matching-refs/tags/" + TAG), "preview tag already occupied")
    stable = api("releases/latest")
    require(stable["id"] == LATEST and stable["tag_name"] == "v1.7.8" and
            stable["immutable"] is True and not stable["prerelease"], "stable baseline changed")

    path = f"release-provenance/{TAG}.json"
    require(git("diff", "--name-only", "HEAD^", "HEAD").decode().splitlines() == [path] and
            git("ls-tree", "HEAD", path).startswith(b"100644 blob "), "promotion scope")
    raw = git("show", "HEAD:" + path)
    proof = parse(raw)
    require(raw == canonical(proof), "noncanonical promotion record")
    tree = "sha1:" + git("rev-parse", "HEAD^{tree}").decode().strip()
    trailers = git("interpret-trailers", "--parse", data=git("show", "-s", "--format=%B", "HEAD"))
    digest = verify_promotion(proof, tree, [s for s in trailers.decode().splitlines()
                                            if s.startswith("HMG-")])
    pulls = api(f"commits/{commit}/pulls?per_page=100")
    pr, = pulls
    check_pr(pulls, api(f"pulls/{pr['number']}/reviews?per_page=100"), commit)
    ticket = sha(canonical([REPOSITORY, commit, tree, digest, run, pr["number"], ENV_ID]))
    if stage == "owner":
        check_owner(api(f"actions/runs/{run}/approvals"), ticket)
    else:
        require(stage == "prepare", "review stage")
    with open(env["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
        summary.write(f"## {TAG} CLI review only\n\nPR #{pr['number']} · {commit}\n\n"
                      f"Source {proof['source_sha']} · {proof['verification_run']}\n\n"
                      f"12 assets, fresh install only · {digest}\n\n")
        for name, value in sorted(proof["assets"].items()):
            summary.write(f"- {name} — {value}\n")
        if stage == "prepare":
            summary.write("\nOwner approval comment\n\n    approve " + ticket + "\n")
        else:
            summary.write("\nOwner review verified for this run. No release was created.\n")


if __name__ == "__main__":
    main(sys.argv[1])
