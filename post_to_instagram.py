    test = requests.get(
        f"{GRAPH_URL}/me",
        params={"fields": "user_id,username", "access_token": token},
        timeout=60
    )
    print("Instagram account:", test.text)
    test.raise_for_status()

    state = load_state()
    batch_files = state["batch_files"]
    batch_posted_files = state["batch_posted_files"]
    daily_posts = state["daily_posts"]

    total_posted = len(batch_posted_files)
    today_posted = int(daily_posts.get(today, 0))

    if total_posted >= TOTAL_POST_LIMIT:
        print("All 35 Reels from this batch have been posted. Automation stopped.")
        return

    requested = get_requested_count()
    remaining_batch = TOTAL_POST_LIMIT - total_posted

    pending_names = [
        name for name in batch_files
        if name not in batch_posted_files and (Path("images") / name).is_file()
    ]

    run_limit = len(pending_names) if requested == "ALL" else requested
    target_successes = min(run_limit, remaining_batch)
    selected_names = pending_names[:target_successes]

    print("Files in this batch:", len(batch_files))
    print("MP4 files pending:", len(pending_names))
    print("Successfully posted from this batch:", total_posted)
    print("Posted today:", today_posted)
    print("Requested successful posts this run:", target_successes)
    print("Selected this run:", len(selected_names))

    if not selected_names:
        print("No pending Reels from this batch.")
        return

    success_count = 0
    failed_files = []

    for index, filename in enumerate(pending_names, start=1):
        if success_count >= target_successes:
            break

        reel = Path("images") / filename
        file_url = (
            f"https://raw.githubusercontent.com/{repository}/"
            f"{quote(branch, safe='')}/images/{quote(filename, safe='')}"
        )

        print(f"\nREEL {index}/{len(selected_names)}: {filename}")

        try:
            media_id, permalink = publish_reel(
                user_id,
                file_url,
                "#ã‚ã‚‰ã‚†ã‚‹è¿½ã„ã‹ã‘ã£ã“ã‚’ç¹°ã‚Šåºƒã’ã‚‹",
                token,
                filename
            )

            save_link(filename, permalink, media_id)

            if filename not in batch_posted_files:
                batch_posted_files.append(filename)

            daily_posts[today] = int(daily_posts.get(today, 0)) + 1

            save_state({
                "batch_files": batch_files,
                "batch_posted_files": batch_posted_files,
                "daily_posts": daily_posts
            })

            if reel.exists():
                reel.unlink()

            success_count += 1
            print("SUCCESS:", filename)
            print("LINK:", permalink or f"Permalink pending; media ID: {media_id}")
            print("Deleted from images.")

        except Exception as exc:
            print("FAILED:", filename)
            print("REASON:", exc)
            print("Keeping file for a future run.")
            failed_files.append(filename)

        if len(batch_posted_files) >= TOTAL_POST_LIMIT:
            print("35 successful Reels from this batch reached. Stopping permanently.")
            break

        if success_count >= target_successes:
            break

        if index < len(pending_names):
            gap = 120
            print(f"Waiting {gap} seconds before next Reel.")
            time.sleep(gap)

    print("\n========== DAILY SUMMARY ==========")
    print("Successful this run:", success_count)
    print("Failed this run:", len(failed_files))
    print("Successfully posted today:", daily_posts.get(today, 0))
    print("Successfully posted from this batch:", len(batch_posted_files))
    print("Remaining to 35:", max(0, TOTAL_POST_LIMIT - len(batch_posted_files)))
    print("===================================")


if __name__ == "__main__":
    main()
