# The user's own PR bodies

Verbatim from cataclysmbn/Cataclysm-BN PRs the user wrote without AI help (template comments and checklists
removed). Match their length and voice. Measured on 420 such PRs (2022 to mid-2025) against 222 AI-assisted ones:

| section        | user median words | AI median words |
| -------------- | ----------------- | --------------- |
| Why            | 9                 | 20              |
| How            | 10                | 31              |
| Testing        | 8                 | 31.5            |

Whole body, counted like the hook: user median 42 words (758 PRs), AI median 83 (222 PRs).
80-89% of the user's sections start lowercase. Em dashes per PR: user 0, AI 2.9.

===== 11034 ci: bundle loading images (the user's rewrite of an AI draft)

## Purpose of change (The Why)

1. make loading screen submission easier
2. prevent repo size bloat due to more graphic assets

## Describe the solution (The How)

1. moved all loading images (and submission) to https://github.com/cataclysmbn/loading-screen
2. bundle it on release
3. add `just loading-screens` for downloading them locally

for example on image submission, see cataclysmbn/loading-screen#2

## Testing

confirmed loading screen images were bundled in https://github.com/scarf005/Cataclysm-BN/actions/runs/45398179812

===== 10752 fix(UI): don't ignore temperature when estimating food spoil (the user's rewrite of an AI draft)

## Purpose of change (The Why)

fix food rot estimation not taking temperature into account, found when testing https://github.com/cataclysmbn/Cataclysm-BN/pull/10691#pullrequestreview-5693279729

## Describe the solution (The How)

reuse temperature helper functions

## Testing

wip

===== 10887 fix(UI): fix broken iso tileset when overmap uses different tileset (the user's rewrite of an AI draft)

## Purpose of change (The Why)

isometric tileset breaks when non-iso tileset is used in overmap. supersedes #9889.

## Describe the solution (The How)

1. the game has two tile contexts (game, overmap)
2. make each of them store its own `iso` flag instead of shareing it
3. so an overmap tileset with `iso: false` no longer affects game tileset.

## Testing

| tileset | before | after |
| --- | --- | --- |
| HitButton_iso | ![](https://raw.githubusercontent.com/scarf005/Cataclysm-BN/assets/iso-tileset-rendering/before.webp) | ![](https://raw.githubusercontent.com/scarf005/Cataclysm-BN/assets/iso-tileset-rendering/after.webp) |

1. set tileset to ISO
2. set overmap tileset to non-ISO
3. confirm rendered game screen isn't glitchy

===== 6438 chore: use V2 save format as default

## Purpose of change (The Why)

resolves #6436

## Describe the solution (The How)

flip enum

## Describe alternatives you've considered

not flip enum

## Testing
![image](https://github.com/user-attachments/assets/a7171e77-a18e-45d4-84b8-30be0ffb174f)

defaults to V2 on world creation

===== 3791 build: fix cmake build

## Purpose of change

fix occasional build failure in local and CI caused by https://github.com/llvm/llvm-project/issues/53950

## Describe the solution

add `C` languages in [`project`](https://cmake.org/cmake/help/latest/command/project.html).

## Describe alternatives you've considered

newer LLVM should fix it

## Testing

worked on my machine. let's see if it works on CI too.

===== 4305 ci: simplify autofix message

## Purpose of change

prevent me from ping DDOSd by bot

## Describe the solution

- simplify autofix message
- remove '@scarf005' which pings me

===== 4327 test: add `no_hope` to mod test blocklist

## Purpose of change

1. the mod overrides many things such as palettes.
2. due to this, it causes countless test failures (like in #4312)
3. we lack staff to maintain it.

## Describe the solution

ignore `no_hope` from testing for the time being.

## Describe alternatives you've considered

extract the mod into third-party mod (`cataclysmbn/no_hope`)?

===== 6499 feat: flagify `BRASS_CATCHER`

## Purpose of change (The Why)

gunmods have been only accepting hardcoded `brass_catcher`. make mods be able to create custom brass catcher items.

## Describe the solution (The How)

make use of unused flag `BRASS_CATCHER`.

## Testing

![image](https://github.com/user-attachments/assets/78f62607-feb0-46ed-94a8-8aa4f7995c12)

1. spawn brass catcher and rifle of your choice (mine m16a4)
2. fire some rounds, check casings are ejected
3. attach brass catcher
4. fire some more rounds
5. confirm it works as usual

## Additional context

found while reviewing https://github.com/cataclysmbnteam/Cataclysm-BN/pull/6495

===== 3750 feat: monster armor for `cold` and `electric`

## Purpose of change

- resolves #3671

## Describe the solution

- added `armor_cold` and `armor_electric`, by copy-pasting implementation of `armor_fire`.
- gave tankbot cold and electricity armor.

## Testing
![image](https://github.com/cataclysmbnteam/Cataclysm-BN/assets/54838975/7277f701-08d7-4869-a28d-76136f3002f3)

1. added magiclysm.
2. spawned tank UGV and debug monster.
3. casted lighting bolt.
4. tankbot took much less damage than debug monster, due to their 72 electric armor.
