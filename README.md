# Voice Router

Choose a speaking rate for an English utterance. A tutorial should give people time to follow along. A routine briefing can move faster.

    python3 router.py "Step one, open the folder."
    python3 router.py "The build is ready." --context "meeting summary"
    python3 router.py "[alert] The service is offline."
    python3 -m unittest -v

The default command prints a JSON delivery plan. On macOS, add **--speak** to use the local system voice. The speech adapter receives the cleaned utterance and rate. Context stays in the router.

A leading tag or explicit scene takes precedence. Otherwise the router checks context, then the words in the line. Ties favor the first matching profile in declaration order. Unmatched text uses chat. Conflicting directions raise an error.

Edit SCENES to change cue phrases and rates in words per minute. Use Python 3.11 or later. No cloud account or model download is required.
