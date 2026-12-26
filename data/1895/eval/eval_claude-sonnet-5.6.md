# Evaluation: claude-sonnet-5.6 vs Willis ground truth

Willis pages covered: 58 (pages 1-61; no claim made about pages outside this range)

- **Willis coverage (recall): 350/377 (92.8%)**
- Exact-key matches: 294; fuzzy-only matches: 56
- Date agreement (matched pairs, both dated): 298/350 (85.1%)
- Content-type agreement (type-blind matches): 351/354 (99.2%)
- Pages-count agreement (matched pairs -- does the model flag the same number of pages this entry spans as Willis does): 311/350 (88.9%)
- Missed Willis rows: 27
- Surplus model rows on Willis-covered pages (review list, NOT false positives -- Willis is partial even within these pages): 122

## Coverage by content type

| Content type | Matched | Total | Coverage |
|---|---:|---:|---:|
| biography | 1 | 1 | 100.0% |
| match information | 308 | 328 | 93.9% |
| newspaper cuttings | 2 | 2 | 100.0% |
| player information | 1 | 1 | 100.0% |
| statistics | 35 | 39 | 89.7% |
| team information | 3 | 6 | 50.0% |

## Missed Willis rows (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 4 | Haviland's XI v Luton Villa Road | 18950803 | match information |
| 13 | Biscuit Factory Stores Married v Biscuit Factory Stores Single | 18950518 | match information |
| 14 | All Saints' v Boys' Brigade | 18950518 | match information |
| 17 | Heath End v St. Laurence's (Reading) | 18950727 | match information |
| 18 | Reading v Marylebone | 18950805 | match information |
| 28 | St. John's Teachers v St. Stephen's Teachers | 18950918 | match information |
| 35 | Parish Church Institute v Fenny Stratford | 18950803 | match information |
| 35 | Parish Church Institute v Moulson | 18950805 | match information |
| 39 | Master H Penton's XI v Hedgerley Home | 18950822 | match information |
| 39 | W Pearce's (Wycombe) XI v Southall | 18950824 | match information |
| 40 | Willingham v YMCA Cambridge | 18950727 | match information |
| 41 | Histon and Impington v A Team of the Old Higher Grade | 18950700 | match information |
| 43 | County of Cambridge Police v Borough Police | 18950803 | match information |
| 49 | Castleton v Stockport | 18950727 | match information |
| 51 | Stockport v Great Moor | 18950810 | match information |
| 54 | Birkenhead Park v Birkenhead Victoria | 18950821 | match information |
| 54 | Birkenhead Park v Ormskirk | 18950817 | match information |
| 54 | Birkenhead Victoria v New Brighton | 18950817 | match information |
| 54 | Bromborough Pool v Birkenhead Police | 18950817 | match information |
| 56 | Reddish Vale v R P Hammond's XI | 18950824 | match information |
| 58 | Birkenhead Victoria team aggregates | 18950901 | team information |
| 58 | Liverpool team aggregates | 18950901 | team information |
| 58 | Northern team aggregates | 18950901 | team information |
| 59 | Birkenhead Victoria First XI player statistics | 18950901 | statistics |
| 60 | Birkenhead Park "A" Team player statistics | 18950901 | statistics |
| 60 | Oxton Second XI player statistics | 18950901 | statistics |
| 60 | Rock Ferry Second XI player statistics | 18950901 | statistics |

## Fuzzy matches below 0.95 similarity (review)

| Page | Willis | Model | Similarity |
|---:|---|---|---:|
| 17 | Heath End v McIlroy's (Reading) | Heath End v Mcilroy's | 0.8 |
| 51 | Phoenix v Martretes | Phœnix v Martertez | 0.811 |
| 52 | Poynton United v Wood Lane (Adlington) | Poynton United v Wood Lane | 0.812 |
| 19 | T.W. Girdlestone's XI v Girdlestoneites (Charterhouse) | TW Girdlestone's XI v Girdlestoneites | 0.828 |
| 17 | Biscuit Factory B XI v White Cross (Basingstoke) | Biscuit Factory B XI v White Cross | 0.829 |
| 20 | Heath Row v Ipsden | Heath End v Ipsden | 0.833 |
| 46 | Wood-Lanes (Adlington) v Poynton Second XI | Wood-Lanes v Poynton Second XI | 0.833 |
| 60 | Oxton First XI player statistics | Oxton player statistics | 0.836 |
| 34 | Chalfont Park v St. Silas (London) | Chalfont Park v St Silas | 0.842 |
| 36 | Cippenham v Carlton London | Cippenham v Carlton | 0.844 |
| 33 | St. Mark's Choir v Little Marlow | St Mark's Choir Bourne End v Little Marlow | 0.845 |
| 3 | Houghton Married v Houghton Single | Houghton Married v Single | 0.847 |
| 4 | Houghton Married v Single | Houghton Married v Houghton Single | 0.847 |
| 49 | Stockport Great Moor v Summer | Stockport Great Moor v Strines | 0.847 |
| 34 | Burnham v Postal Telegraph (London) | Burnham v Postal Telegraph | 0.852 |
| 59 | Birkenhead Park A player statistics | Birkenhead Victoria player statistics | 0.861 |
| 60 | Rock Ferry First XI player statistics | Rock Ferry player statistics | 0.862 |
| 56 | Cheetham v Levenshulme Second XI | Cheetham Second XI v Levenshulme Second XI | 0.865 |
| 33 | Wycombe Alexandra v Beethoven (London) | Wycombe Alexandra v Beethoven | 0.866 |
| 3 | Waterlow's v St. Matthew's, Luton | Waterlow's v St Matthew's | 0.868 |
| 4 | Waterlow's v St Matthew's, Luton | Waterlow's v St Matthew's | 0.868 |
| 42 | Assistants v Professors and Demonstrators | New Museums Professors And Demonstrators v Assistants | 0.872 |
| 60 | Birkenhead Park First XI player statistics | Birkenhead Park player statistics | 0.88 |
| 54 | Worcestershire v Cheshire | Cheshire v Worcester | 0.889 |
| 54 | Mr Wynne's XI v Mr Griffith's XI | Wynne's XI v Griffith's XI | 0.889 |
| 60 | Birkenhead Victoria First XI player statistics | Birkenhead Victoria player statistics | 0.892 |
| 34 | Colman Green v Gerrards Cross | Culham Green v Gerrards Cross | 0.897 |
| 49 | Lancashire Hill SS v Haughton Wesleyans | Lancashire Hill SS v Haughton Wesleyans First XI | 0.897 |
| 3 | Silston v Maulden | Silsoe v Maulden | 0.909 |
| 33 | Amersham v Harlesden | Amersham UCC v Harlesden | 0.909 |
| 33 | Rayners XI v Permanent Staff of the 3rd Batt. Oxford Light Infantry | Rayners XI v Permanent Staff Third Battalion Oxford Light Infantry | 0.91 |
| 49 | Mr G H Ling's XI v Cheadle | GH Ling's XI v Cheadle | 0.913 |
| 57 | Phoenix v Cornbrook | Phœnix v Cornbrook | 0.919 |
| 9 | Dunstable Second XI v Houghton | Dunstable Town Second XI v Houghton | 0.923 |
| 9 | Dunstable First XI v Aston Clinton | Dunstable Town First XI v Aston Clinton | 0.932 |
| 57 | Phoenix Second XI v Moseley Second XI | Phœnix Second XI v Mossley Second XI | 0.932 |
| 7 | Hookliffe v Woburn | Hockliffe v Woburn | 0.944 |
| 48 | Garston v Liverpool 2nd | Garston v Liverpool Second XI | 0.945 |
| 56 | Chorlton A Team v Macclesfield Conservative | Chorlton A Team v Macclesfield Conservative Club | 0.945 |
| 49 | Phoenix v Manchester South End | Phœnix v Manchester South End | 0.949 |

## Surplus model rows on Willis-covered pages (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 4 | R H Haviland's XI v Luton Villa Road | 18950803 | match information |
| 7 | Houghton v Westoning | 18950812 | match information |
| 8 | Luton Volunteers v Rest Of Battalion | 18950810 | match information |
| 13 | Biscuit Factory Stores Married v Single | 18950518 | match information |
| 13 | Reading Observer | 18950525 | newspaper cuttings |
| 14 | All Saints' v Boys' Brigade First Wokingham Company Second XI | 18950518 | match information |
| 15 | Earley St Peter's | 18950525 | team information |
| 17 | Heath End v St Lawrence's | 18950727 | match information |
| 18 | Reading v MCC | 18950805 | match information |
| 18 | Sunningdale School team aggregates | 18950000 | statistics |
| 19 | Sunningdale School team aggregates | 18950000 | statistics |
| 19 | TW Girdlestone's XI team aggregates | 18950000 | statistics |
| 24 | Abingdon team aggregates | 18950000 | statistics |
| 26 | Newtown team aggregates | 18950000 | statistics |
| 26 | Speen team aggregates | 18950000 | statistics |
| 27 | Royal Berks Seed Establishment Team Aggregates | 18950000 | statistics |
| 28 | Biscuit Factory Player Statistics | 18950000 | statistics |
| 28 | Biscuit Factory Team Aggregates | 18950000 | statistics |
| 28 | Royal Berks Seed Establishment Player Statistics | 18950000 | statistics |
| 28 | Royal Berks Seed Establishment Team Aggregates | 18950000 | statistics |
| 28 | St John's Sunday School Teachers v St Stephen's Sunday School Teachers | 18950918 | match information |
| 28 | Sunningdale School Team Aggregates | 18950000 | statistics |
| 29 | Lechlade | 18951031 | newspaper cuttings |
| 30 | Maidenhead team aggregates | 18950000 | statistics |
| 32 | St John's | 18950720 | team information |
| 32 | Wycombe | 18950720 | team information |
| 34 | Gerrards Cross v Osborne Stevens & Co | 18950731 | match information |
| 35 | Parish Church v Fenny Stratford St Martin | 18950803 | match information |
| 35 | Parish Church v Moulsoe | 18950805 | match information |
| 39 | H Penton's XI v Hedgerley Home | 18950822 | match information |
| 39 | W Pearce's XI v Southall Gas Works | 18950824 | match information |
| 40 | Willingham v Cambridge YMCA | 18950727 | match information |
| 41 | Histon And Impington v Old Higher Grade | 18950727 | match information |
| 43 | Cambridge County Police v Cambridge Borough Police | 18950807 | match information |
| 43 | KS Ranjitsinhji | 18950000 | biography |
| 50 | Bollington v Heaton Mersey | 18950727 | match information |
| 50 | GH Ling's XI v Cheadle | 18950727 | match information |
| 50 | Lancashire Hill Sunday School v Haughton Wesleyans First XI | 18950727 | match information |
| 50 | Macclesfield v Poynton | 18950727 | match information |
| 50 | Phoenix v Manchester South End | 18950727 | match information |
| 50 | Reddish Vale v Denton Wesleyans | 18950727 | match information |
| 50 | St Matthew's v Hanover Second XI | 18950727 | match information |
| 50 | St Thomas' Athletic v Norbury Second XI | 18950727 | match information |
| 50 | Stockport Congregational v Reddish St Elisabeth's | 18950727 | match information |
| 50 | Stockport Great Moor v Strines | 18950727 | match information |
| 50 | Urmston v Bramall | 18950727 | match information |
| 51 | Hanover v Heywood's Excelsior | 18950810 | match information |
| 51 | Poynton v Great Moor | 18950810 | match information |
| 52 | Bollington Second XI v Bugsworth | 18950810 | match information |
| 52 | Bollington v Sandbach | 18950810 | match information |
| 52 | Bramall v Stockport Second XI | 18950810 | match information |
| 52 | Cheadle Hulme Second XI v Sale Second XI | 18950810 | match information |
| 52 | Hanover Second XI v Heywood's Excelsior Second XI | 18950810 | match information |
| 52 | Hanover v Heywood's Excelsior | 18950810 | match information |
| 52 | Hazel Grove v Hazel Grove Tradesmen | 18950810 | match information |
| 52 | Kersal v Heaton Mersey | 18950810 | match information |
| 52 | Lancashire Hill Second XI v Stockport Lads' Club | 18950810 | match information |
| 52 | Macclesfield v Levenshulme | 18950810 | match information |
| 52 | Phœnix v Marteries | 18950810 | match information |
| 52 | Poynton v Great Moor | 18950810 | match information |
| 52 | St Joseph's v St Thomas' | 18950810 | match information |
| 52 | Stockport v Little Lever | 18950810 | match information |
| 54 | Birkenhead | 18950824 | newspaper cuttings |
| 54 | Bromborough Pool v Police | 18950817 | match information |
| 54 | Park v Ormskirk | 18950817 | match information |
| 54 | Park v Victoria | 18950821 | match information |
| 54 | Victoria v New Brighton | 18950817 | match information |
| 55 | All Saints | 18950800 | team information |
| 55 | Birkenhead Park v Ormskirk | 18950817 | match information |
| 55 | Birkenhead St Mary's v Tranmere Wesley | 18950817 | match information |
| 55 | Birkenhead Victoria v New Brighton | 18950817 | match information |
| 55 | Bromborough Pool v Birkenhead Police | 18950817 | match information |
| 55 | Liverpool v Rock Ferry | 18950817 | match information |
| 55 | Neston And District v Kirkdale Wesleyans | 18950817 | match information |
| 55 | Oxton v Huyton | 18950817 | match information |
| 55 | Port Sunlight v Helsby | 18950817 | match information |
| 55 | Spital v Boughton Hall | 18950817 | match information |
| 55 | Woodland v Kingsley | 18950819 | match information |
| 56 | Reddish Vale v RP Hammond's Team | 18950824 | match information |
| 56 | St Thomas' Athletic | 18950826 | team information |
| 57 | Bollington v Fairfield | 18950824 | match information |
| 57 | Cheetham Second XI v Levenshulme Second XI | 18950824 | match information |
| 57 | Chorlton A Team v Macclesfield Conservative | 18950824 | match information |
| 57 | Didsbury Second XI v Poynton Second XI | 18950824 | match information |
| 57 | Didsbury v Poynton | 18950824 | match information |
| 57 | Lads' Club Second XI v St Thomas' Athletic | 18950824 | match information |
| 57 | Reddish St Joseph's team aggregates | 18950000 | statistics |
| 57 | Reddish Vale v RP Hammond's XI | 18950824 | match information |
| 57 | Seymour Mead's v Stockport Post Office | 18950821 | match information |
| 57 | St Thomas' Athletic | 18950830 | team information |
| 57 | Stockport Congregational Second XI v Longsight Third XI | 18950824 | match information |
| 57 | Stockport Second XI v Cheadle Hulme Second XI | 18950824 | match information |
| 57 | Stockport v Cheadle Hulme | 18950824 | match information |
| 58 | Birkenhead Victoria team aggregates | 18950000 | statistics |
| 58 | Liverpool team aggregates | 18950000 | statistics |
| 58 | Northern team aggregates | 18950000 | statistics |
| 59 | Birkenhead Park team aggregates | 18950000 | statistics |
| 59 | Birkenhead St Mary's match list | 18950914 | team information |
| 59 | Birkenhead Victoria team aggregates | 18950000 | statistics |
| 59 | Bromborough Pool match list | 18950914 | team information |
| 59 | Mersey match list | 18950914 | team information |
| 59 | Oxton match list | 18950914 | team information |
| 59 | Oxton team aggregates | 18950000 | statistics |
| 59 | Rock Ferry team aggregates | 18950000 | statistics |
| 59 | St Aidan's team aggregates | 18950000 | statistics |
| 59 | St John's match list | 18950914 | team information |
| 59 | Tranmere Wesley match list | 18950914 | team information |
| 60 | Birkenhead Park team aggregates | 18950000 | statistics |
| 60 | Birkenhead Victoria team aggregates | 18950000 | statistics |
| 60 | Oxton team aggregates | 18950000 | statistics |
| 60 | Rock Ferry team aggregates | 18950000 | statistics |
| 61 | Birkenhead Park player statistics | 18950000 | statistics |
| 61 | Birkenhead Victoria player statistics | 18950000 | statistics |
| 61 | Birkenhead Victoria team aggregates | 18950000 | statistics |
| 61 | Bootle v Birkenhead Victoria | 18950907 | match information |
| 61 | Formby v New Brighton | 18950907 | match information |
| 61 | Liverpool v Oxton | 18950907 | match information |
| 61 | Oxton player statistics | 18950000 | statistics |
| 61 | Oxton team aggregates | 18950000 | statistics |
| 61 | Rock Ferry player statistics | 18950000 | statistics |
| 61 | Rock Ferry team aggregates | 18950000 | statistics |
| 61 | Rock Ferry v Cheadle Hulme | 18950907 | match information |
