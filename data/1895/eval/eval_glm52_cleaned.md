# Evaluation: glm52_cleaned vs Willis ground truth

Willis pages covered: 58 (pages 1-61; no claim made about pages outside this range)

- **Willis coverage (recall): 342/377 (90.7%)**
- Exact-key matches: 270; fuzzy-only matches: 72
- Date agreement (matched pairs, both dated): 289/342 (84.5%)
- Content-type agreement (type-blind matches): 343/346 (99.1%)
- Pages-count agreement (matched pairs -- does the model flag the same number of pages this entry spans as Willis does): 291/342 (85.1%)
- Missed Willis rows: 35
- Surplus model rows on Willis-covered pages (review list, NOT false positives -- Willis is partial even within these pages): 114

## Coverage by content type

| Content type | Matched | Total | Coverage |
|---|---:|---:|---:|
| biography | 1 | 1 | 100.0% |
| match information | 302 | 328 | 92.1% |
| newspaper cuttings | 2 | 2 | 100.0% |
| player information | 1 | 1 | 100.0% |
| statistics | 35 | 39 | 89.7% |
| team information | 1 | 6 | 16.7% |

## Missed Willis rows (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 13 | Biscuit Factory Stores Married v Biscuit Factory Stores Single | 18950518 | match information |
| 16 | Reading School match list | 18950802 | team information |
| 18 | Reading v Marylebone | 18950805 | match information |
| 26 | Burghclere v Newtown | 18950000 | match information |
| 26 | Stockcross match list | 18950000 | team information |
| 28 | St. John's Teachers v St. Stephen's Teachers | 18950918 | match information |
| 33 | Rayners XI v Permanent Staff of the 3rd Batt. Oxford Light Infantry | 18950805 | match information |
| 35 | Parish Church Institute v Fenny Stratford | 18950803 | match information |
| 35 | Parish Church Institute v Moulson | 18950805 | match information |
| 37 | Stokenchurch v Skirmett | 18950806 | match information |
| 38 | Wycombe Belle Vue Wanderers v Holloway's Boot Operatives CC | 18950824 | match information |
| 39 | Master H Penton's XI v Hedgerley Home | 18950822 | match information |
| 41 | Histon and Impington v A Team of the Old Higher Grade | 18950700 | match information |
| 43 | County of Cambridge Police v Borough Police | 18950803 | match information |
| 46 | Langley v Leek Highfield | 18950615 | match information |
| 49 | Bollington v Heaton Mersey | 18950727 | match information |
| 49 | Castleton v Stockport | 18950727 | match information |
| 49 | Mr G H Ling's XI v Cheadle | 18950727 | match information |
| 51 | Macclesfield v Levenshulme | 18950810 | match information |
| 51 | Stockport v Great Moor | 18950810 | match information |
| 53 | Lancashire Hill Second XI v Harpurhey Wesleyans Second XI | 18950817 | match information |
| 53 | Manchester v Cheadle Hulme | 18950817 | match information |
| 54 | Birkenhead Park v Birkenhead Victoria | 18950821 | match information |
| 54 | Birkenhead Park v Ormskirk | 18950817 | match information |
| 54 | Birkenhead Victoria v New Brighton | 18950817 | match information |
| 54 | Bromborough Pool v Birkenhead Police | 18950817 | match information |
| 56 | Bollington v Fairfield | 18950824 | match information |
| 57 | Phoenix v Cornbrook | 18950824 | match information |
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
| 39 | Four Veterans v Four Juniors | Four Veterans v Four Juniors Single Wicket | 0.8 |
| 52 | Poynton United v Wood Lane (Adlington) | Poynton United v Wood Lane | 0.812 |
| 51 | St Joseph's (Reddish) v St Thomas' (Hyde) | St Joseph's Handen v St Thomas' (hyde) | 0.827 |
| 50 | Reddish St Joseph's v Union Street Hyde | Reddish St Joseph's v Union-Street Recreation | 0.829 |
| 14 | All Saints' v Boys' Brigade | All Saints' v Boys' Brigade Second XI | 0.833 |
| 20 | Heath Row v Ipsden | Heath End v Ipsden | 0.833 |
| 33 | Wycombe Alexandra v Beethoven (London) | Wycombe Alexandra v Brethoven | 0.836 |
| 60 | Oxton First XI player statistics | Oxton player statistics | 0.836 |
| 49 | Lancashire Hill SS v Haughton Wesleyans | Lancaster Hill SS v Haughton Wesleyans First XI | 0.837 |
| 26 | Stockcross v Chieveley | Stockcross v Chilterney | 0.844 |
| 33 | St. Mark's Choir v Little Marlow | St Mark's Choir Bourne End v Little Marlow | 0.845 |
| 49 | Stockport Great Moor v Summer | Stockport Great Moor v Strines | 0.847 |
| 26 | Bradfield v A. Sutton's XI | Milfield v A Sutton's XI | 0.851 |
| 46 | Stockport Second XI v Werneth Second XI | Stockport v Werneth Second XI | 0.853 |
| 51 | Cheadle Hulme Second XI v Sale Second XI | Cheadle Hulme v Sale Second XI | 0.857 |
| 56 | Lads' Club Second XI v St Thomas' Athletic | Lane End Second XI v St Thomas' Athletic | 0.861 |
| 59 | Birkenhead Park A player statistics | Birkenhead Victoria player statistics | 0.861 |
| 60 | Rock Ferry First XI player statistics | Rock Ferry player statistics | 0.862 |
| 51 | Phoenix v Martretes | Phoenix v Marsters | 0.865 |
| 51 | Bramall v Stockport Second XI | Bramall First XI v Stockport Second XI | 0.866 |
| 4 | Waterlow's v St Matthew's, Luton | Waterlow's v St Matthew's | 0.868 |
| 57 | Reddish St Joseph's v Hyde St Thomas' | St Joseph's v Hyde St Thomas' | 0.871 |
| 42 | Assistants v Professors and Demonstrators | New Museums Professors And Demonstrators v Assistants | 0.872 |
| 46 | Levenshulme Second XI v Macclesfield Second XI | Levenshulme v Macclesfield Second XI | 0.878 |
| 60 | Birkenhead Park First XI player statistics | Birkenhead Park player statistics | 0.88 |
| 54 | Mr Wynne's XI v Mr Griffith's XI | Wynne's XI v Griffith's XI | 0.889 |
| 60 | Birkenhead Victoria First XI player statistics | Birkenhead Victoria player statistics | 0.892 |
| 22 | Thames Bank Iron Works v Borough Police | Thames Bank Ironworks v Honour Police | 0.895 |
| 56 | Reddish Vale v R P Hammond's XI | Reddish Vale v R P Hammond's Team | 0.903 |
| 3 | Silston v Maulden | Silsoe v Maulden | 0.909 |
| 33 | Amersham v Harlesden | Amersham UCC v Harlesden | 0.909 |
| 21 | Newbury v 49th Regimental District | Newbury v 43rd Regimental District | 0.912 |
| 46 | Heaton Mersey Second XI v South Manchester Second XI | Heaton Mersey Third XI v South Manchester Second XI | 0.913 |
| 51 | Lancashire-Hill Second XI v Stockport Lads' Club | Lancashire-Hill Second XI v Stockport Lads' Club First XI | 0.913 |
| 34 | Colman Green v Gerrards Cross | Colham Green v Gerrards Cross | 0.931 |
| 9 | Dunstable First XI v Aston Clinton | Dunstable Town First XI v Aston Clinton | 0.932 |
| 53 | Lancashire Hill v Harpurhey Wesleyans | Lancashire-Hill BS v Harpurhey Wesleyans | 0.935 |
| 18 | Reading v C.E. Keyser's XI | Reading v C E Keymer's XI | 0.936 |
| 19 | T.W. Girdlestone's XI v Girdlestoneites (Charterhouse) | T W Girdlestone's XI v Girdlestones Charterhouse | 0.939 |
| 21 | Burghclere v Adbury House | Burghclere v Ashbury House | 0.941 |
| 7 | Hookliffe v Woburn | Hockliffe v Woburn | 0.944 |
| 59 | YMCA v Ravenscroft | YMCA v Raverscroft | 0.944 |
| 48 | Garston v Liverpool 2nd | Garston v Liverpool Second XI | 0.945 |
| 56 | Chorlton A Team v Macclesfield Conservative | Chorlton A Team v Macclesfield Conservative Club | 0.945 |
| 21 | Wantage v Ardington | Wantage v Andington | 0.947 |
| 46 | Bollington v Buxton | Bollington v Huxton | 0.947 |

## Surplus model rows on Willis-covered pages (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 7 | Houghton v Westoning | 18950812 | match information |
| 8 | Luton Volunteers v Rest Of Battalion | 18950810 | match information |
| 13 | Biscuit Factory Stores Married v Single | 18950518 | match information |
| 13 | Reading Observer | 18950000 | newspaper cuttings |
| 18 | Reading v MCC | 18950800 | match information |
| 18 | Sunningdale School team aggregates | 18950000 | statistics |
| 19 | Sunningdale School team aggregates | 18950000 | statistics |
| 19 | T W Girdlestone's XI team aggregates | 18950000 | statistics |
| 26 | Buckingham v Newtown | 18950000 | match information |
| 26 | Newtown team aggregates | 18950000 | statistics |
| 26 | Speen team aggregates | 18950000 | statistics |
| 27 | Royal Berks Seed Establishment team aggregates | 18950000 | statistics |
| 28 | Biscuit Factory player statistics | 18950000 | statistics |
| 28 | Biscuit Factory team aggregates | 18950000 | statistics |
| 28 | Royal Berks Seed Establishment player statistics | 18950000 | statistics |
| 28 | Royal Berks Seed Establishment team aggregates | 18950000 | statistics |
| 28 | St John's Sunday School Teachers v St Stephen's Sunday School Teachers | 18950918 | match information |
| 28 | Sunningdale School team aggregates | 18950000 | statistics |
| 29 | Lechlade | 18951031 | team information |
| 30 | Maidenhead team aggregates | 18950000 | statistics |
| 33 | Bayners XI v Permanent Staff Of The Second Batt Oxford Light Infantry | 18950805 | match information |
| 34 | Gerrards Cross v Osborne Stevens & Co | 18950731 | match information |
| 34 | Wycombe Marsh PL | 18950730 | organisation information |
| 35 | Parish Church v Moulsoe | 18950805 | match information |
| 35 | Parish Church v Penny Stratford St Martin | 18950803 | match information |
| 37 | Stokechurch v Shiremill | 18950806 | match information |
| 38 | Bella Vue Wanderers v Holloway's Boot Operatives | 18950824 | match information |
| 39 | H Penton's XI v Hedgerley Home | 18950823 | match information |
| 41 | Histon And Impington v Old Higher Grade | 18950000 | match information |
| 43 | County v Borough Police | 18950807 | match information |
| 43 | KS Ranjitsinhji | 18950000 | biography |
| 43 | Leading Batsmen player statistics | 18950800 | statistics |
| 46 | Langley v Lane End Highfield | 18950615 | match information |
| 49 | G H Lloyd's XI v Cheadle | 18950727 | match information |
| 49 | Hollington v Heaton Mersey | 18950727 | match information |
| 50 | Bollington v Heaton Mersey | 18950727 | match information |
| 50 | G H Ling's XI v Cheshire | 18950727 | match information |
| 50 | Lancashire Hill SS v Haughton Wesleyans First XI | 18950000 | match information |
| 50 | Macclesfield v Poynton | 18950727 | match information |
| 50 | Phoenix v Manchester South End | 18950727 | match information |
| 50 | Reddish Vale v Denton Wesleyans | 18950727 | match information |
| 50 | St Matthew's v Hanover Second XI | 18950727 | match information |
| 50 | St Thomas' Athletic v Norbury Second XI | 18950727 | match information |
| 50 | Stockport Congregational v Reddish St Elisabeth's | 18950727 | match information |
| 50 | Stockport Great Moor v Sirines | 18950727 | match information |
| 50 | Urmston v Bramall | 18950727 | match information |
| 51 | Hanover First XI v Heywood's Excelsior First XI | 18950810 | match information |
| 51 | Macclesfield v Lever-Daulby | 18950810 | match information |
| 51 | Poynton v Great Moor | 18950810 | match information |
| 52 | Bollington Second XI v Bosworth | 18950000 | match information |
| 52 | Bollington v Sandbach | 18950000 | match information |
| 52 | Bramall First XI v Stockport Second XI | 18950000 | match information |
| 52 | Chadle Hulme Second XI v Sale Second XI | 18950810 | match information |
| 52 | Hanover First XI v Heywood's Excelsior First XI | 18950810 | match information |
| 52 | Hanover Second XI v Heywood's Excelsior Second XI | 18950810 | match information |
| 52 | Hazel Grove v Hazel Grove Tradesmen | 18950000 | match information |
| 52 | Kersal v Heaton Mersey | 18950810 | match information |
| 52 | Lancashire-Hill Second XI v Stockport Lads' Club First XI | 18950810 | match information |
| 52 | Macclesfield v Lavenshulme | 18950000 | match information |
| 52 | Phoenix v Martinrigg | 18950810 | match information |
| 52 | Poynton v Great Moor | 18950813 | match information |
| 52 | St Joseph's (reddish) v St Thomas' (hyde) | 18950810 | match information |
| 52 | Stockport v Little Lever | 18950000 | match information |
| 53 | Harpurhey BS v Haslingden Wesleyans Second XI | 18950817 | match information |
| 53 | Manchester v Cheshire Rolling | 18950817 | match information |
| 54 | Bromboro Pool | 18950817 | newspaper cuttings |
| 54 | Bromboro Pool v Police | 18950817 | match information |
| 54 | Ormskirk v Park | 18950817 | match information |
| 54 | Park v Victoria | 18950821 | match information |
| 54 | Victoria v New Brighton | 18950817 | match information |
| 55 | Birkenhead Park v Ormskirk | 18950817 | match information |
| 55 | Birkenhead St Mary's v Tranmere Wesley | 18950817 | match information |
| 55 | Birkenhead Victoria v New Brighton | 18950817 | match information |
| 55 | Bromborough Pool v Birkenhead Police | 18950817 | match information |
| 55 | Helsby v Port Sunlight | 18950817 | match information |
| 55 | Liverpool v Rock Ferry | 18950817 | match information |
| 55 | Neston And District v Kirkdale Wesleyans | 18950817 | match information |
| 55 | Oxton v Huyton | 18950817 | match information |
| 55 | Spital v Boughton Hall | 18950817 | match information |
| 55 | Woodland v Kingsley | 18950819 | match information |
| 56 | Hollinwood v Fairfield | 18950824 | match information |
| 57 | Bollington v Fairfield | 18950824 | match information |
| 57 | Cheetham v Levenshulme Second XI | 18950824 | match information |
| 57 | Chorlton A Team v Macclesfield Conservatives | 18950824 | match information |
| 57 | Didsbury Second XI v Poynton Second XI | 18950824 | match information |
| 57 | Didsbury v Poynton | 18950824 | match information |
| 57 | Lads' Club Second XI v St Thomas' Athletic | 18950824 | match information |
| 57 | Phoenix v Conservatives | 18950824 | match information |
| 57 | Reddish Vale v R P Hammond's Team | 18950824 | match information |
| 57 | Sixworks Men's v Stockport Post Office | 18950821 | match information |
| 57 | Stockport Congregationals Second XI v Longsight Second XI | 18950824 | match information |
| 57 | Stockport Second XI v Cheadle Hulme Second XI | 18950824 | match information |
| 57 | Stockport v Cheadle Hulme | 18950824 | match information |
| 58 | Birkenhead Victoria team aggregates | 18950000 | statistics |
| 58 | Liverpool team aggregates | 18950000 | statistics |
| 58 | Northern team aggregates | 18950000 | statistics |
| 59 | Birkenhead Park team aggregates | 18950000 | statistics |
| 59 | Birkenhead Victoria team aggregates | 18950000 | statistics |
| 59 | Oxton team aggregates | 18950000 | statistics |
| 59 | Rock Ferry Second XI player statistics | 18950000 | statistics |
| 59 | Rock Ferry Second XI team aggregates | 18950000 | statistics |
| 59 | Rock Ferry team aggregates | 18950000 | statistics |
| 59 | St Aidan's team aggregates | 18950000 | statistics |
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
