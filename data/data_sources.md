# Data Sources — H16 Vision-2030 Simulator

## Primary
| # | Source | URL | Use | License |
|---|--------|-----|-----|---------|
| 1 | Synthetic agent + transition generator | `src/v2030_sim/data.py` | 1,000 agents · 12-sector matrix | MIT |

## Secondary / reference
| Source | URL | Use |
|--------|-----|-----|
| UAE Vision 2030 / D33 | https://u.ae/en/about-the-uae/strategies-initiatives-and-awards/strategies-plans-and-visions | Strategic sector list (ICT, Healthcare, Finance, Energy, Education) |
| Dubai Statistics Center | https://www.dsc.gov.ae/en-us/Pages/default.html | Sector-mix prior |
| Federal Authority for Government Human Resources (FAHR) | https://www.fahr.gov.ae/ | Public-sector employment context |
| ILO Stat | https://ilostat.ilo.org/ | Cross-country sector flow benchmarks |
| WEF — *Future of Jobs Report 2023* | https://www.weforum.org/publications/the-future-of-jobs-report-2023/ | AI displacement rate priors |

## How to regenerate
```bash
python -m v2030_sim.data
python -m v2030_sim.models
```

## Attribution
If publishing simulator-based scenario analyses, cite the WEF *Future of Jobs Report 2023* for the AI-displacement rate priors and Dubai Statistics Center for any sector-mix calibration data.
