# Sources

Every external file this project uses: where it came from, its size, its SHA-256 checksum, when it was fetched, and what it is. The files themselves sit in `sources/data/`, which Git ignores.

## Form 5500 filings, plan year 2024, "Latest" version (`data/form-5500-2024/`)

Publisher: US Department of Labor, Employee Benefits Security Administration (EBSA), Form 5500 public datasets. Fetched 2026-12-19 02:32–02:33 UTC (2026-12-18 evening, US Pacific). Server last-modified dates: 2026-12-01. No account or sign-in.

The base address is `https://www.askebsa.dol.gov/FOIA%20Files/2024/Latest/`. A request to `askebsa.dol.gov` without `www` is redirected (301) there. The index page that lists these files (`https://www.dol.gov/agencies/ebsa/about-ebsa/our-activities/public-disclosure/foia/form-5500-datasets`) refused scripted requests ("Access Denied") and was not opened in this session. The addresses follow its naming and match the sizes recorded in the earlier background note.

### Downloaded zips

| File | Bytes | SHA-256 | What it is |
|---|---:|---|---|
| `F_5500_2024_Latest.zip` | 28,768,822 | `dd2e819ea02498b5a24be13496ddd5ff9d20b1466174df6cb4dabc0fb5d69acd` | Main Form 5500. One row per filing: plan, sponsor, administrator, filing status, which schedules are attached. |
| `F_SCH_H_2024_Latest.zip` | 15,201,377 | `60403c33e5ebb17271eadcf955c14f2784859ef9bda90625888eb5520c850c91` | Schedule H: financial statements for large plans, line by line, plus the auditor's name. |
| `F_SCH_I_2024_Latest.zip` | 3,735,807 | `24b84842b0a8045ef77cac121d8f60a5e0f6c627bcc624b436a49b5e3b5b8b26` | Schedule I: short financial statements for small plans that file the full Form 5500. |
| `F_5500_SF_2024_Latest.zip` | 136,758,786 | `e8bfe63972693123a88d71792cba07055407a49d3082b884b7263240d249c048` | Form 5500-SF, the short form for small plans. It includes its own assets, income and expense lines. |

Total: 184,464,792 bytes.

### Unzipped contents

Each zip holds one CSV and its layout file, which is the field dictionary: position, name, type, size.

| File | Bytes | SHA-256 |
|---|---:|---|
| `f_5500_2024_latest.csv` | 137,289,199 | `cadf494ebdfa985cee4d1c9a39b4841bf4a7037e795057398438e8229460606a` |
| `f_5500_2024_latest_layout.txt` | 4,748 | `524c8ee27ba5c04ef0854e982b151f8000cb182b61c07feade5fcf22e46c6634` |
| `F_SCH_H_2024_latest.csv` | 47,676,503 | `77b83a0eadf48c99620f862bdbd1035eeec2b63347008ff60761b75ab1469f73` |
| `F_SCH_H_2024_latest_layout.txt` | 5,851 | `b7ae1968b05dbb9379d25cc57b29b775f5e0b823c89f384a90150f701e07a943` |
| `F_SCH_I_2024_latest.csv` | 17,094,174 | `229795a6c0d72184d64c76fb6cd0dc7f6d6cfee34703c713f0bc97a95e91a301` |
| `F_SCH_I_2024_latest_layout.txt` | 3,051 | `2987cd1683f6497d88758a8aa59a5fd2b9dc509c1bb5f4672993db145765fdd4` |
| `f_5500_sf_2024_latest.csv` | 601,717,342 | `b0e8e4691e9a55f9a8dba2a84239fef94d92ee745d3091ad16bffb94329aae30` |
| `f_5500_sf_2024_latest_layout.txt` | 7,008 | `c04af2f9d66e3a7c171afa890c488c865ce8176a008ce2ee0454c0acb59d6bcb` |

Row counts, without the header row: main form 227,233; Schedule H 88,268; Schedule I 59,915; 5500-SF 801,289.

### Layout files

Each layout is also published on its own, at `<base>/<ZIP NAME>_layout.txt` (for example `F_SCH_H_2024_Latest_layout.txt`). The published copies were fetched separately. Their checksums are identical to the copies inside the zips, which are listed above. Only the zip copies are kept: on this Mac's case-insensitive disk the two copies share a name.

## Form instructions and filing-system documents

These were read for the arithmetic rules and for what the filing system (EFAST2) checks. Public US Department of Labor EBSA and GAO/OIG reference documents:
- The 2024 Form 5500 instructions, as text.
- The 2024 Form 5500-SF form (`2024-form-5500-sf.pdf`, from `https://www.dol.gov/sites/dolgov/files/ebsa/employers-and-advisers/plan-administration-and-compliance/reporting-and-filing/form-5500/2024-form-5500-sf.pdf`).
- The EFAST2 guides.
- GAO and Inspector General report texts.

## Single filings read for the hand-check

40 filings, 52,780,311 bytes in all, fetched 2026-12-18 one at a time. Each is the PDF that the Department of Labor's public filing search (`https://www.efast.dol.gov/5500Search/`) opens for a filing id: `https://efast2-filings-public.s3.amazonaws.com/prd/<year>/<month>/<day>/<filing id>.pdf`, where the date is the first eight digits of the id. No account or sign-in. The 30 sampled filings are in `results/hand-check-30.csv`. The PDFs are filer-submitted and were only converted to text, never opened by a program that runs their content.

A second hand-check, of mismatches across years, read 60 more filings the same way (30 from 2024 and the 30 filings they pair with from 2023): 92,368,037 bytes, fetched 2026-12-18. Addresses are in `results/hand-check-across-30.csv`.

## Form 5500 filings, form year 2024, "All" version (`data/form-5500-2024-all/`)

Same publisher. Fetched 2026-12-19 02:53 UTC by plain request, with no account; file sizes match the server's stated lengths. The base address is `https://www.askebsa.dol.gov/FOIA%20Files/2024/All/`. The checksums below were recomputed on 2026-12-18 and each unzipped copy was checked against its zip.

| File | Bytes | SHA-256 |
|---|---:|---|
| `F_5500_2024_All.zip` | 30,752,609 | `ac5d3df7626b6d8ee06fe607ce25253ba390c408d8a7944825f67c9fd42f17c5` |
| `F_SCH_H_2024_All.zip` | 16,883,763 | `e5a6d7a080d6e7fe07f9bf41b97722c2d87a18e786ad474e9f3c25256db1d8f3` |
| `F_SCH_I_2024_All.zip` | 3,859,294 | `92d81e9920a3525c8fad5543fa3651838ec4e47c8baaf28a6de326090b024083` |
| `F_5500_SF_2024_All.zip` | 140,072,460 | `ad0735517afe12707144b8e5f66b1e7fa766359c2c5656e9d0e8a88a422ed9c6` |

Total: 191,568,126 bytes.

| Unzipped file | Bytes | SHA-256 | Rows |
|---|---:|---|---:|
| `f_5500_2024_all.csv` | 146,689,464 | `d0dc4aa1ef537642c28caa168e8e8aef1772ea069282eaa1c6154cf7b575fa5e` | 242,391 |
| `F_SCH_H_2024_all.csv` | 53,133,260 | `d9fde4302e17f90676470709920a9c4ad4e850c4083ba8017567b110ff149c97` | 98,240 |
| `F_SCH_I_2024_all.csv` | 17,692,301 | `ea25f35066419bf81aecf23425e0cf84070c47f08152190ac87b662da9d91765` | 62,034 |
| `f_5500_sf_2024_all.csv` | 615,643,287 | `225c0f1fb4ff628bdd688d14e7fbb9939ec02265439fca4e1031a6661c4e62b2` | 819,659 |

The four layout files are byte-identical to the "Latest" ones above. No filing id repeats within a file, and every filing id in "Latest" is also in "All".

What "All" holds that "Latest" does not, by filing status:

| File | Received, also in "Latest" | Received, not in "Latest" | Filing error | Processing stopped |
|---|---:|---:|---:|---:|
| Main form | 227,233 | 10,008 | 4,801 | 349 |
| 5500-SF | 801,289 | 15,769 | 2,242 | 359 |

Of the received filings missing from "Latest", 97% have a filing in "Latest" for the same sponsor, plan number and plan-year start: they are earlier versions that a later filing replaced. Schedule H and Schedule I carry no status of their own; joined to the main form by filing id, 4,215 Schedule H rows and 359 Schedule I rows belong to error-status filings.

## Form 5500 filings, form year 2023, "Latest" version (`data/form-5500-2023/`)

Same fetch and checksum verification process as the "All" files. The base address is `https://www.askebsa.dol.gov/FOIA%20Files/2023/Latest/`.

| File | Bytes | SHA-256 |
|---|---:|---|
| `F_5500_2023_Latest.zip` | 29,398,988 | `c0f8ddc7910117996c9527693b129f4fa9dab5fa54a82e097e7367401fbd4cee` |
| `F_SCH_H_2023_Latest.zip` | 15,286,923 | `cb33ff73ed7f22bd051a8fb735d95f2edeae975b13933c33476215bbcdcd8811` |
| `F_SCH_I_2023_Latest.zip` | 3,832,597 | `a3e90cefd59669a158c9e6073f8482ddeea51d6ede901f3c5537fb61ff5055dc` |
| `F_5500_SF_2023_Latest.zip` | 131,238,115 | `f9a8f561f9971c6eb7ec6f09cc0e5398e744306432f6325e317a4148a84d1bd2` |

Total: 179,756,623 bytes.

| Unzipped file | Bytes | SHA-256 | Rows |
|---|---:|---|---:|
| `f_5500_2023_latest.csv` | 140,721,833 | `ba735e0630b764165acc6f03620fd5bcd1fae3c2332aed4dbabe5a6f5a63f201` | 232,307 |
| `F_SCH_H_2023_latest.csv` | 47,899,137 | `6f062edcd8e0b40340e9e76e9534759c35e617cdbbb942bbc066236aeb361678` | 89,068 |
| `F_SCH_I_2023_latest.csv` | 17,553,672 | `41e69cb3337364cd140370f8692527a3f1681b91e227811f00f32d6bf20ac3d6` | 61,694 |
| `f_5500_sf_2023_latest.csv` | 574,558,661 | `d31f56e4f59a722c1ceec4c4556e509262f2bc76f13647686731c2cdb98a2a92` | 764,885 |

The four layout files are byte-identical to the 2024 ones, so the field names are the same in both years. Every row in the main form and the 5500-SF has the status "received".
