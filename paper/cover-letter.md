# Cover letter draft — [VENUE TO BE CHOSEN; do not send without author approval]

Dear Editors,

We submit "Soft-Decoder Rescue for Marked AI Images: A Small Real Gain, a Gate That Does Not Help, and the Attacker-Marking Trade-Off" by Shakira Tabassum, Md Sunjidul Islam, and H.N. Ashiqur Ruhullah for consideration at [venue].

Passive detectors and watermark decoders are increasingly combined for AI-image detection, but fusion is usually evaluated where marks are intact or absent, against static baselines, and without asking what happens when a watermark is planted on a real photograph. We extract TrustMark's pre-error-correction soft decoder evidence, fuse it with the official UniversalFakeDetect probe in probability space, and evaluate seven decision rules on a fresh 4,000-source lockbox (five generators, 13 edit views, 104,000 scored rows) at photograph-calibrated operating points, with marked, unmarked, photographic, and attacker-marked arms reported separately.

Our findings are deliberately narrow. Centred soft-decoder rescue improves primary marked recall by 1.7 percentage points over static fusion (95% CI [1.1, 2.5]) — real, but below a 5-point practical margin. A reliability gate adds nothing. Unmarked images gain nothing. And every agreement-based rule flags 50–72% of attacker-marked real photographs, while exact-payload checking alone remains at photographic false-alarm levels at lower recall. We believe the attacker-marking frontier, the negative gate result, and the diagnostic account of three fusion-evaluation failures will be of direct use to researchers and deployers in media forensics.

We disclose in the manuscript that two pre-registered sanity gates failed and test evaluation proceeded once under a recorded override, with rationale; that the passive detector is weak on modern generators; and that photographic risk is observed, not certified. Code, manifests, and per-source scores are preserved for reproduction; images are withheld pending dataset-licence confirmation.

[Originality / not-under-consideration-elsewhere / author-approval / AI-use-disclosure statements to be completed per venue policy and approved by all authors.]

Sincerely,
[Corresponding author, affiliation, contact — to confirm]
