# Evaluation: gemini_glm vs Willis ground truth

Willis pages covered: 58 (pages 1-61; no claim made about pages outside this range)

- **Willis coverage (recall): 356/377 (94.4%)**
- Exact-key matches: 304; fuzzy-only matches: 52
- Date agreement (matched pairs, both dated): 267/356 (75.0%)
- Content-type agreement (type-blind matches): 353/353 (100.0%)
- Pages-count agreement (matched pairs -- does the model flag the same number of pages this entry spans as Willis does): 304/356 (85.4%)
- Missed Willis rows: 21
- Surplus model rows on Willis-covered pages (review list, NOT false positives -- Willis is partial even within these pages): 90

## Coverage by content type

| Content type | Matched | Total | Coverage |
|---|---:|---:|---:|
| biography | 1 | 1 | 100.0% |
| match information | 314 | 328 | 95.7% |
| newspaper cuttings | 2 | 2 | 100.0% |
| player information | 1 | 1 | 100.0% |
| statistics | 36 | 39 | 92.3% |
| team information | 2 | 6 | 33.3% |

## Missed Willis rows (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 13 | Biscuit Factory Stores Married v Biscuit Factory Stores Single | 18950518 | match information |
| 18 | Reading v Marylebone | 18950805 | match information |
| 26 | Stockcross match list | 18950000 | team information |
| 28 | St. John's Teachers v St. Stephen's Teachers | 18950918 | match information |
| 35 | Parish Church Institute v Fenny Stratford | 18950803 | match information |
| 35 | Parish Church Institute v Moulson | 18950805 | match information |
| 39 | Master H Penton's XI v Hedgerley Home | 18950822 | match information |
| 40 | Sutton v Haddenham | 18950727 | match information |
| 41 | Histon and Impington v A Team of the Old Higher Grade | 18950700 | match information |
| 53 | Langley v Crosley | 18950817 | match information |
| 54 | Birkenhead Park v Birkenhead Victoria | 18950821 | match information |
| 54 | Birkenhead Park v Ormskirk | 18950817 | match information |
| 54 | Birkenhead Victoria v New Brighton | 18950817 | match information |
| 54 | Bromborough Pool v Birkenhead Police | 18950817 | match information |
| 57 | Phoenix Second XI v Moseley Second XI | 18950824 | match information |
| 58 | Birkenhead Victoria team aggregates | 18950901 | team information |
| 58 | Formby team aggregates | 18950000 | statistics |
| 58 | Liverpool team aggregates | 18950901 | team information |
| 58 | Northern team aggregates | 18950901 | team information |
| 58 | Prescot team aggregates | 18950000 | statistics |
| 60 | Birkenhead Park "A" Team player statistics | 18950901 | statistics |

## Fuzzy matches below 0.95 similarity (review)

| Page | Willis | Model | Similarity |
|---:|---|---|---:|
| 52 | Poynton United v Wood Lane (Adlington) | Poynton United v Wood Lane | 0.812 |
| 19 | T.W. Girdlestone's XI v Girdlestoneites (Charterhouse) | T W Girdlestone's XI v Girdlestoneites | 0.818 |
| 39 | W Pearce's (Wycombe) XI v Southall | W Pearce's XI v Southall | 0.821 |
| 43 | County of Cambridge Police v Borough Police | County Police v Borough Police | 0.822 |
| 51 | Bollington v Sandbach | Bollington First XI v Sandbach | 0.824 |
| 14 | All Saints' v Boys' Brigade | All Saints' v Boys' Brigade Second XI | 0.833 |
| 20 | Heath Row v Ipsden | Heath End v Ipsden | 0.833 |
| 46 | Wood-Lanes (Adlington) v Poynton Second XI | Wood-Lanes v Poynton Second XI | 0.833 |
| 60 | Oxton First XI player statistics | Oxton player statistics | 0.836 |
| 33 | St. Mark's Choir v Little Marlow | St Mark's Choir Bourne End v Little Marlow | 0.845 |
| 4 | Houghton Married v Single | Houghton Married v Houghton Single | 0.847 |
| 49 | Stockport Great Moor v Summer | Stockport Great Moor v Strines | 0.847 |
| 60 | Rock Ferry First XI player statistics | Rock Ferry player statistics | 0.862 |
| 56 | Cheetham v Levenshulme Second XI | Cheetham Second XI v Levenshulme Second XI | 0.865 |
| 51 | Bramall v Stockport Second XI | Bramall First XI v Stockport Second XI | 0.866 |
| 42 | Assistants v Professors and Demonstrators | New Museums Professors And Demonstrators v Assistants | 0.872 |
| 46 | Levenshulme Second XI v Macclesfield Second XI | Levenshulme v Macclesfield Second XI | 0.878 |
| 60 | Birkenhead Park First XI player statistics | Birkenhead Park player statistics | 0.88 |
| 51 | Macclesfield v Levenshulme | Macclesfield v Leyd-Shulme | 0.885 |
| 54 | Worcestershire v Cheshire | Cheshire v Worcester | 0.889 |
| 54 | Mr Wynne's XI v Mr Griffith's XI | Wynne's XI v Griffith's XI | 0.889 |
| 60 | Birkenhead Victoria First XI player statistics | Birkenhead Victoria player statistics | 0.892 |
| 34 | Colman Green v Gerrards Cross | Colesh Green v Gerrards Cross | 0.897 |
| 49 | Lancashire Hill SS v Haughton Wesleyans | Lancashire Hill SS v Haughton Wesleyans First XI | 0.897 |
| 53 | Lancashire Hill Second XI v Harpurhey Wesleyans Second XI | Lancashire-Hill SS v Harpurhey Wesleyans Second XI | 0.897 |
| 3 | Silston v Maulden | Silsoe v Maulden | 0.909 |
| 49 | Mr G H Ling's XI v Cheadle | GH Ling's XI v Cheadle | 0.913 |
| 51 | Lancashire-Hill Second XI v Stockport Lads' Club | Lancashire-Hill Second XI v Stockport Lads' Club First XI | 0.913 |
| 20 | Biscuit Factory B XI v Causton's Athletic | Biscuit Factory Second XI v Causton's Athletic | 0.918 |
| 17 | Biscuit Factory B XI v White Cross (Basingstoke) | Biscuit Factory Second XI v White Cross (basingstoke) | 0.931 |
| 9 | Dunstable First XI v Aston Clinton | Dunstable Town First XI v Aston Clinton | 0.932 |
| 59 | Birkenhead Park A player statistics | Birkenhead Park A Team player statistics | 0.933 |
| 53 | Lancashire Hill v Harpurhey Wesleyans | Lancashire-Hill SS v Harpurhey Wesleyans | 0.935 |
| 45 | Cambridge Borough Police v Cambridge County Police | Cambridge Borough Police v Cambs County Police | 0.938 |
| 7 | Hookliffe v Woburn | Hockliffe v Woburn | 0.944 |
| 48 | Garston v Liverpool 2nd | Garston v Liverpool Second XI | 0.945 |
| 51 | Phoenix v Martretes | Phoenix v Martretez | 0.947 |

## Surplus model rows on Willis-covered pages (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 7 | Houghton v Westoning | 18950812 | match information |
| 8 | Luton Volunteers v Rest Of Battalion | 18950800 | match information |
| 13 | Married v Single | 18950518 | match information |
| 18 | Reading v MCC | 18950800 | match information |
| 18 | Sunningdale School team aggregates | 18950000 | statistics |
| 19 | Sunningdale School team aggregates | 18950000 | statistics |
| 24 | Abingdon team aggregates | 18950000 | statistics |
| 26 | Speen team aggregates | 18950000 | statistics |
| 27 | Royal Berks Seed Establishment team aggregates | 18950000 | statistics |
| 28 | Biscuit Factory player statistics | 18950000 | statistics |
| 28 | Royal Berks Seed Establishment player statistics | 18950000 | statistics |
| 28 | St John's Sunday School Teachers v St Stephen's Sunday School Teachers | 18950918 | match information |
| 29 | Lechlade annual dinner | 18951031 | organisation information |
| 30 | Maidenhead team aggregates | 18950000 | statistics |
| 34 | Gerrards Cross v Osborne Stevens & Co | 18950731 | match information |
| 34 | Wycombe Marsh FC organisation information | 18950730 | organisation information |
| 35 | Parish Church v Fenny Stratford S Martin | 18950803 | match information |
| 35 | Parish Church v Moulsoe | 18950805 | match information |
| 39 | H Penton's XI v Hedgerley Home | 18950822 | match information |
| 40 | Hoare's Sutton XI v Haddenham XII | 18950727 | match information |
| 41 | Histon And Impington v Old Higher Grade | 18950727 | match information |
| 43 | KS Ranjitsinhji | 18950000 | biography |
| 43 | Leading Batsmen Averages | 18950804 | statistics |
| 50 | Bollington v Heaton Mersey | 18950727 | match information |
| 50 | G H Ling's XI v Cheadle | 18950727 | match information |
| 50 | Lancashire Hill S S v Haughton Wesleyans First XI | 18950727 | match information |
| 50 | Macclesfield v Poynton | 18950727 | match information |
| 50 | Phoenix v Manchester South End | 18950727 | match information |
| 50 | Reddish Vale v Denton Wesleyans | 18950727 | match information |
| 50 | St Matthew's v Hanover Second XI | 18950727 | match information |
| 50 | St Thomas' Athletic v Norbury Second XI | 18950727 | match information |
| 50 | Stockport Congregational v Reddish St Elisabeth's | 18950727 | match information |
| 50 | Stockport Great Moor v Strines | 18950727 | match information |
| 50 | Urmston v Bramall | 18950727 | match information |
| 51 | Hanover First XI v Heywood's Excelsior First XI | 18950000 | match information |
| 52 | Bollington First XI v Bugsworth | 18950800 | match information |
| 52 | Bollington v Sandbach | 18950800 | match information |
| 52 | Bramall First XI v Stockport Second XI | 18950800 | match information |
| 52 | Cheadle Hulme Second XI v Sale Second XI | 18950800 | match information |
| 52 | Hanover Second XI v Heywood's Excelsior Second XI | 18950800 | match information |
| 52 | Hazel Grove v Hazel Grove Tradesmen | 18950800 | match information |
| 52 | Heaton Mersey v Kersal | 18950800 | match information |
| 52 | Lancashire-Hill Second XI v Stockport Lads' Club First XI | 18950800 | match information |
| 52 | Macclesfield v Lavenshulme | 18950800 | match information |
| 52 | Phoenix v Martirires | 18950800 | match information |
| 52 | St Joseph's (reddish) v St Thomas' (hyde) | 18950803 | match information |
| 52 | Stockport v Great Moor | 18950803 | match information |
| 52 | Stockport v Little Lever | 18950800 | match information |
| 53 | Langley v Sutton | 18950817 | match information |
| 54 | Birkenhead Advertiser | 18950817 | newspaper cuttings |
| 54 | Bromborough Pool v Police First XI | 18950817 | match information |
| 54 | Park v Ormskirk | 18950817 | match information |
| 54 | Park v Victoria | 18950821 | match information |
| 54 | Victoria v New Brighton | 18950817 | match information |
| 55 | All Saints' v Tranmere Wesley | 18950817 | match information |
| 55 | Bebington Bible Class v St John's Second XI | 18950817 | match information |
| 55 | Birkenhead Park v Ormskirk | 18950000 | match information |
| 55 | Birkenhead St Mary's v Tranmere Wesley | 18950817 | match information |
| 55 | Birkenhead Victoria v New Brighton | 18950000 | match information |
| 55 | Bromborough Pool v Birkenhead Police | 18950817 | match information |
| 55 | Helsby v Port Sunlight | 18950817 | match information |
| 55 | Liverpool v Rock Ferry | 18950000 | match information |
| 55 | Neston And District v Kirkdale Wesleyans | 18950817 | match information |
| 55 | Oxton v Huyton | 18950000 | match information |
| 55 | Spital v Boughton Hall | 18950000 | match information |
| 55 | Woodland v Kingsley | 18950819 | match information |
| 57 | Bollington v Fairfield | 18950000 | match information |
| 57 | Cheetham v Levenshulme Second XI | 18950000 | match information |
| 57 | Chorlton A Team v Macclesfield Conservative | 18950000 | match information |
| 57 | Didsbury Second XI v Poynton Second XI | 18950000 | match information |
| 57 | Didsbury v Poynton | 18950824 | match information |
| 57 | Lads' Club Second XI v St Thomas' Athletic | 18950000 | match information |
| 57 | Reddish Vale v R P Hammond's XI | 18950824 | match information |
| 57 | Seymour Mead's XI v Stockport Post Office | 18950821 | match information |
| 57 | Stockport Congregational Second XI v Longsight Third XI | 18950824 | match information |
| 57 | Stockport Second XI v Cheadle Hulme Second XI | 18950824 | match information |
| 57 | Stockport v Cheadle Hulme | 18950824 | match information |
| 59 | Rock Ferry Second XI player statistics | 18950900 | statistics |
| 61 | Birkenhead Victoria player statistics | 18950000 | statistics |
| 61 | Birkenhead Victoria players | 18950000 | player information |
| 61 | Bootle v Birkenhead Victoria | 18950907 | match information |
| 61 | Formby v New Brighton | 18950907 | match information |
| 61 | Liverpool v Oxton | 18950907 | match information |
| 61 | Oxton player statistics | 18950000 | statistics |
| 61 | Oxton players | 18950000 | player information |
| 61 | Parkites (Birkenhead Park) player statistics | 18950000 | statistics |
| 61 | Parkites (Birkenhead Park) players | 18950000 | player information |
| 61 | Rock Ferry player statistics | 18950000 | statistics |
| 61 | Rock Ferry players | 18950000 | player information |
| 61 | Rock Ferry v Cheadle Hulme | 18950907 | match information |
