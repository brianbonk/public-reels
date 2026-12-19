# public-reels

Public media host for Brian's Instagram and LinkedIn posts. Buffer pulls files from raw.githubusercontent.com,
so media must be on `master` before it is scheduled.

Only media belongs here. The brianboenk content automation (instructions, config, data, scripts) lives in the
private repo `brianbonk/brianboenk-content`; its runs copy finished brianboenk media into `brianboenk/<week>/<post>/`
and push it to `master`. Do not add automation code, prompts or data to this repo.
