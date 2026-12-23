# Evaluation: reconciled_glm vs Willis ground truth

Willis pages covered: 58 (pages 1-61; no claim made about pages outside this range)

- **Willis coverage (recall): 358/377 (95.0%)**
- Exact-key matches: 303; fuzzy-only matches: 55
- Date agreement (matched pairs, both dated): 305/358 (85.2%)
- Content-type agreement (type-blind matches): 356/360 (98.9%)
- Pages-count agreement (matched pairs -- does the model flag the same number of pages this entry spans as Willis does): 324/358 (90.5%)
- Missed Willis rows: 19
- Surplus model rows on Willis-covered pages (review list, NOT false positives -- Willis is partial even within these pages): 88

## Coverage by content type

| Content type | Matched | Total | Coverage |
|---|---:|---:|---:|
| biography | 1 | 1 | 100.0% |
| match information | 316 | 328 | 96.3% |
| newspaper cuttings | 2 | 2 | 100.0% |
| player information | 1 | 1 | 100.0% |
| statistics | 37 | 39 | 94.9% |
| team information | 1 | 6 | 16.7% |

## Missed Willis rows (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 13 | Biscuit Factory Stores Married v Biscuit Factory Stores Single | 18950518 | match information |
| 14 | All Saints' v Boys' Brigade | 18950518 | match information |
| 25 | Newbury match list | 18950000 | team information |
| 26 | Stockcross match list | 18950000 | team information |
| 28 | St. John's Teachers v St. Stephen's Teachers | 18950918 | match information |
| 34 | Wycombe v Oriel | 18950806 | match information |
| 35 | Parish Church Institute v Fenny Stratford | 18950803 | match information |
| 35 | Parish Church Institute v Moulson | 18950805 | match information |
| 39 | Master H Penton's XI v Hedgerley Home | 18950822 | match information |
| 41 | Histon and Impington v A Team of the Old Higher Grade | 18950700 | match information |
| 54 | Birkenhead Park v Birkenhead Victoria | 18950821 | match information |
| 54 | Birkenhead Park v Ormskirk | 18950817 | match information |
| 54 | Birkenhead Victoria v New Brighton | 18950817 | match information |
| 54 | Bromborough Pool v Birkenhead Police | 18950817 | match information |
| 58 | Birkenhead Victoria team aggregates | 18950901 | team information |
| 58 | Liverpool team aggregates | 18950901 | team information |
| 58 | Northern team aggregates | 18950901 | team information |
| 59 | Birkenhead Victoria First XI player statistics | 18950901 | statistics |
| 60 | Birkenhead Park "A" Team player statistics | 18950901 | statistics |

## Fuzzy matches below 0.95 similarity (review)

| Page | Willis | Model | Similarity |
|---:|---|---|---:|
| 17 | Heath End v McIlroy's (Reading) | Heath End v Mcilroy's | 0.8 |
| 52 | Poynton United v Wood Lane (Adlington) | Poynton United v Wood Lane | 0.812 |
| 39 | W Pearce's (Wycombe) XI v Southall | W Pearce's XI v Southall | 0.821 |
| 43 | County of Cambridge Police v Borough Police | County Police v Borough Police | 0.822 |
| 59 | Birkenhead Park A player statistics | Birkenhead Victoria XI player statistics | 0.827 |
| 17 | Heath End v St. Laurence's (Reading) | Heath End v St Laurence's | 0.828 |
| 17 | Biscuit Factory B XI v White Cross (Basingstoke) | Biscuit Factory B XI v White Cross | 0.829 |
| 20 | Heath Row v Ipsden | Heath End v Ipsden | 0.833 |
| 60 | Oxton First XI player statistics | Oxton player statistics | 0.836 |
| 40 | Sutton v Haddenham | Sutton XI v Haddenham XII | 0.837 |
| 40 | Married v Single | Married XI v Single XI | 0.842 |
| 33 | St. Mark's Choir v Little Marlow | St Mark's Choir Bourne End v Little Marlow | 0.845 |
| 49 | Stockport Great Moor v Summer | Stockport Great Moor v Strines | 0.847 |
| 46 | Stockport Second XI v Werneth Second XI | Stockport v Werneth Second XI | 0.853 |
| 60 | Rock Ferry First XI player statistics | Rock Ferry player statistics | 0.862 |
| 51 | Bramall v Stockport Second XI | Bramall First XI v Stockport Second XI | 0.866 |
| 42 | Assistants v Professors and Demonstrators | New Museums Professors And Demonstrators v Assistants | 0.872 |
| 46 | Levenshulme Second XI v Macclesfield Second XI | Levenshulme v Macclesfield Second XI | 0.878 |
| 60 | Birkenhead Park First XI player statistics | Birkenhead Park player statistics | 0.88 |
| 54 | Worcestershire v Cheshire | Cheshire v Worcester | 0.889 |
| 60 | Birkenhead Victoria First XI player statistics | Birkenhead Victoria player statistics | 0.892 |
| 49 | Lancashire Hill SS v Haughton Wesleyans | Lancashire Hill SS v Haughton Wesleyans First XI | 0.897 |
| 54 | Mr Wynne's XI v Mr Griffith's XI | W Wynne's XI v W Griffith's XI | 0.897 |
| 53 | Lancashire Hill Second XI v Harpurhey Wesleyans Second XI | Lancashire-Hill S S v Harpurhey Wesleyans Second XI | 0.907 |
| 3 | Silston v Maulden | Silsoe v Maulden | 0.909 |
| 33 | Amersham v Harlesden | Amersham UCC v Harlesden | 0.909 |
| 49 | Mr G H Ling's XI v Cheadle | GH Ling's XI v Cheadle | 0.913 |
| 51 | Lancashire-Hill Second XI v Stockport Lads' Club | Lancashire-Hill Second XI v Stockport Lads' Club First XI | 0.913 |
| 20 | Biscuit Factory B XI v Causton's Athletic | Biscuit Factory Second XI v Causton's Athletic | 0.918 |
| 53 | Lancashire Hill v Harpurhey Wesleyans | Lancashire-Hill S S v Harpurhey Wesleyans | 0.923 |
| 3 | Sewers Lime Works v Blows Down Lime Works | Sowell Lime Works v Blows Down Lime Works | 0.927 |
| 34 | Colman Green v Gerrards Cross | Colham Green v Gerrards Cross | 0.931 |
| 9 | Dunstable First XI v Aston Clinton | Dunstable Town First XI v Aston Clinton | 0.932 |
| 45 | Cambridge Borough Police v Cambridge County Police | Cambridge Borough Police v Cambs County Police | 0.938 |
| 51 | Macclesfield v Levenshulme | Macclesfield v Lever-Shulme | 0.943 |
| 7 | Hookliffe v Woburn | Hockliffe v Woburn | 0.944 |
| 48 | Garston v Liverpool 2nd | Garston v Liverpool Second XI | 0.945 |

## Surplus model rows on Willis-covered pages (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 7 | Houghton v Westoning | 18950812 | match information |
| 8 | Luton Volunteers v Rest Of Battalion | 18950810 | match information |
| 13 | Biscuit Factory Stores Married v Single | 18950518 | match information |
| 14 | All Saints' v Boys' Brigade First Wokingham Company Second XI | 18950518 | match information |
| 18 | Sunningdale School team aggregates | 18950000 | statistics |
| 19 | T W Girdlestone's XI team aggregates | 18950000 | statistics |
| 24 | Abingdon team aggregates | 18950000 | statistics |
| 26 | Newtown team aggregates | 18950000 | statistics |
| 27 | Royal Berks Seed Establishment team aggregates | 18950000 | statistics |
| 28 | Biscuit Factory player statistics | 18950900 | statistics |
| 28 | Biscuit Factory team aggregates | 18950900 | statistics |
| 28 | Royal Berks Seed Establishment player statistics | 18950900 | statistics |
| 28 | Royal Berks Seed Establishment team aggregates | 18950900 | statistics |
| 28 | St John's Sunday School Teachers v St Stephen's Sunday School Teachers | 18950918 | match information |
| 28 | Sunningdale School team aggregates | 18950900 | statistics |
| 29 | Lechlade annual dinner | 18951031 | organisation information |
| 34 | Gerrards Cross v Osborne Stevens & Co | 18950731 | match information |
| 34 | High Wycombe v Oriel | 18950806 | match information |
| 34 | Wycombe Marsh FC organisation information | 18950730 | organisation information |
| 35 | Parish Church v Fenny Stratford S Martin | 18950803 | match information |
| 35 | Parish Church v Moulsoe | 18950805 | match information |
| 39 | H Penton's XI v Hedgerley Home | 18950822 | match information |
| 41 | Histon And Impington v Old Higher Grade | 18950727 | match information |
| 43 | KS Ranjitsinhji | 18950000 | biography |
| 50 | Bollington v Heaton Mersey | 18950727 | match information |
| 50 | G H Ling's XI v Cheadle | 18950727 | match information |
| 50 | Lancashire Hill Sunday School v Haughton Wesleyans First XI | 18950727 | match information |
| 50 | Macclesfield v Poynton | 18950727 | match information |
| 50 | Phoenix v Manchester South End | 18950727 | match information |
| 50 | Reddish Vale v Denton Wesleyans | 18950727 | match information |
| 50 | St Matthew's v Hanover Second XI | 18950727 | match information |
| 50 | St Thomas' Athletic v Norbury Second XI | 18950727 | match information |
| 50 | Stockport Congregational v Reddish St Elisabeth's | 18950727 | match information |
| 50 | Stockport Great Moor v Strines | 18950727 | match information |
| 50 | Urmston v Bramall | 18950727 | match information |
| 52 | Bollington Second XI v Bugsworth | 18950810 | match information |
| 52 | Bollington v Sandbach | 18950810 | match information |
| 52 | Bramall First XI v Stockport Second XI | 18950810 | match information |
| 52 | Cheadle Hulme Second XI v Sale Second XI | 18950810 | match information |
| 52 | Hanover Second XI v Heywood's Excelsior Second XI | 18950810 | match information |
| 52 | Hazel Grove v Hazel Grove Tradesmen | 18950810 | match information |
| 52 | Kersal v Heaton Mersey | 18950810 | match information |
| 52 | Lancashire-Hill Second XI v Stockport Lads' Club First XI | 18950810 | match information |
| 52 | Macclesfield v Levenshulme | 18950810 | match information |
| 52 | Phoenix v Marterers | 18950810 | match information |
| 52 | St Joseph's (reddish) v St Thomas' (hyde) | 18950810 | match information |
| 52 | Stockport v Great Moor | 18950810 | match information |
| 52 | Stockport v Little Lever | 18950810 | match information |
| 54 | Bromborough Pool v Birkenhead Victoria | 18950817 | newspaper cuttings |
| 54 | Bromborough Pool v Police First XI | 18950817 | match information |
| 54 | The Park v Ormskirk | 18950817 | match information |
| 54 | The Park v Victoria | 18950821 | match information |
| 54 | Victoria v New Brighton | 18950817 | match information |
| 55 | All Saints' v Wesley | 18950817 | match information |
| 55 | Bebington Bible Class v St John's Second XI | 18950817 | match information |
| 55 | Birkenhead Park v Ormskirk | 18950817 | match information |
| 55 | Birkenhead St Mary's v Tranmere Wesley | 18950817 | match information |
| 55 | Birkenhead Victoria v New Brighton | 18950817 | match information |
| 55 | Bromborough Pool v Birkenhead Police | 18950817 | match information |
| 55 | Helsby v Port Sunlight | 18950817 | match information |
| 55 | Liverpool v Rock Ferry | 18950817 | match information |
| 55 | Neston And District v Kirkdale Wesleyans | 18950817 | match information |
| 55 | Oxton v Huyton | 18950817 | match information |
| 55 | Spital v Broughton Hall | 18950817 | match information |
| 55 | Woodland v Kingsley | 18950819 | match information |
| 57 | Bollington v Fairfield | 18950824 | match information |
| 57 | Cheadle Hulme v Stockport | 18950824 | match information |
| 57 | Cheetham v Levenshulme Second XI | 18950824 | match information |
| 57 | Chorlton v Macclesfield Conservative Club | 18950824 | match information |
| 57 | Didsbury Second XI v Poynton Second XI | 18950824 | match information |
| 57 | Didsbury v Poynton | 18950824 | match information |
| 57 | Lads' Club Second XI v St Thomas' Athletic | 18950824 | match information |
| 57 | Reddish Vale v R P Hammond's XI | 18950824 | match information |
| 57 | Seymour Mead's v Stockport Post Office | 18950821 | match information |
| 57 | Stockport Congregational Second XI v Longsight Third XI | 18950824 | match information |
| 57 | Stockport Second XI v Cheadle Hulme Second XI | 18950824 | match information |
| 58 | Birkenhead Victoria team aggregates | 18950000 | statistics |
| 58 | Liverpool team aggregates | 18950000 | statistics |
| 58 | Northern team aggregates | 18950000 | statistics |
| 59 | Rock Ferry Second XI player statistics | 18950900 | statistics |
| 61 | Birkenhead Park player statistics | 18950900 | statistics |
| 61 | Birkenhead Victoria player statistics | 18950900 | statistics |
| 61 | Bootle v Birkenhead Victoria | 18950907 | match information |
| 61 | Formby v New Brighton | 18950907 | match information |
| 61 | Liverpool v Oxton | 18950907 | match information |
| 61 | Oxton player statistics | 18950900 | statistics |
| 61 | Rock Ferry player statistics | 18950900 | statistics |
| 61 | Rock Ferry v Cheadle Hulme | 18950907 | match information |
