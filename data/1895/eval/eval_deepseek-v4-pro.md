# Evaluation: deepseek-v4-pro vs Willis ground truth

Willis pages covered: 58 (pages 1-61; no claim made about pages outside this range)

- **Willis coverage (recall): 330/377 (87.5%)**
- Exact-key matches: 245; fuzzy-only matches: 85
- Date agreement (matched pairs, both dated): 243/330 (73.6%)
- Content-type agreement (type-blind matches): 337/338 (99.7%)
- Pages-count agreement (matched pairs -- does the model flag the same number of pages this entry spans as Willis does): 257/330 (77.9%)
- Missed Willis rows: 47
- Surplus model rows on Willis-covered pages (review list, NOT false positives -- Willis is partial even within these pages): 123

## Coverage by content type

| Content type | Matched | Total | Coverage |
|---|---:|---:|---:|
| biography | 1 | 1 | 100.0% |
| match information | 296 | 328 | 90.2% |
| newspaper cuttings | 0 | 2 | 0.0% |
| player information | 1 | 1 | 100.0% |
| statistics | 29 | 39 | 74.4% |
| team information | 3 | 6 | 50.0% |

## Missed Willis rows (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 4 | Haviland's XI v Luton Villa Road | 18950803 | match information |
| 11 | Dunstable Second XI v Carter's | 18950824 | match information |
| 13 | Biscuit Factory Stores Married v Biscuit Factory Stores Single | 18950518 | match information |
| 14 | All Saints' v Boys' Brigade | 18950518 | match information |
| 16 | Reading School team aggregates | 18950715 | statistics |
| 20 | Gentlemen of Berkshire v C.D. Rose's XI | 18950816 | match information |
| 22 | Gentlemen Of Berkshire v CD Rose's XI | 18950817 | match information |
| 24 | Abingdon player statistics | 18950000 | statistics |
| 25 | Newbury team aggregates | 18950000 | statistics |
| 26 | Burghclere v Newtown | 18950000 | match information |
| 26 | Stockcross team aggregates | 18950000 | statistics |
| 27 | 49th Regimental District team aggregates | 18950000 | statistics |
| 27 | Biscuit Factory team aggregates | 18950000 | statistics |
| 28 | St. John's Teachers v St. Stephen's Teachers | 18950918 | match information |
| 29 | Lechlade team aggregates | 18950000 | statistics |
| 33 | High Wycombe v E. Stevens' XI | 18950803 | match information |
| 33 | Rayners XI v Permanent Staff of the 3rd Batt. Oxford Light Infantry | 18950805 | match information |
| 35 | Parish Church Institute v Fenny Stratford | 18950803 | match information |
| 35 | Parish Church Institute v Moulson | 18950805 | match information |
| 37 | Stokenchurch v Skirmett | 18950806 | match information |
| 38 | Marlow v J Monro Walker's XI | 18950824 | match information |
| 38 | Wycombe Belle Vue Wanderers v Holloway's Boot Operatives CC | 18950824 | match information |
| 39 | Four Veterans v Four Juniors | 18950826 | match information |
| 39 | W Pearce's (Wycombe) XI v Southall | 18950824 | match information |
| 41 | Cambridge | 18950803 | newspaper cuttings |
| 41 | Histon and Impington v A Team of the Old Higher Grade | 18950700 | match information |
| 43 | Cambridge | 18950810 | newspaper cuttings |
| 43 | County of Cambridge Police v Borough Police | 18950803 | match information |
| 46 | Langley v Leek Highfield | 18950615 | match information |
| 49 | Bollington v Heaton Mersey | 18950727 | match information |
| 51 | Macclesfield v Levenshulme | 18950810 | match information |
| 51 | St Joseph's (Reddish) v St Thomas' (Hyde) | 18950810 | match information |
| 53 | Lancashire Hill Second XI v Harpurhey Wesleyans Second XI | 18950817 | match information |
| 53 | Manchester v Cheadle Hulme | 18950817 | match information |
| 54 | Birkenhead Park v Birkenhead Victoria | 18950821 | match information |
| 54 | Birkenhead Park v Ormskirk | 18950817 | match information |
| 54 | Birkenhead Victoria v New Brighton | 18950817 | match information |
| 54 | Bromborough Pool v Birkenhead Police | 18950817 | match information |
| 54 | Woodland team aggregates | 18950000 | statistics |
| 56 | Bollington v Fairfield | 18950824 | match information |
| 57 | Phoenix Second XI v Moseley Second XI | 18950824 | match information |
| 57 | Phoenix v Cornbrook | 18950824 | match information |
| 58 | Birkenhead Victoria team aggregates | 18950901 | team information |
| 58 | Formby team aggregates | 18950000 | statistics |
| 58 | Liverpool team aggregates | 18950901 | team information |
| 58 | Northern team aggregates | 18950901 | team information |
| 58 | Prescot team aggregates | 18950000 | statistics |

## Fuzzy matches below 0.95 similarity (review)

| Page | Willis | Model | Similarity |
|---:|---|---|---:|
| 54 | Mr Wynne's XI v Mr Griffith's XI | Mr Wynne's Team v Mr Griffith's Team | 0.812 |
| 11 | Dunstable Second XI v Caddington | Town Second XI v Caddington | 0.814 |
| 51 | Cheadle Hulme Second XI v Sale Second XI | Cheadle Hulme v Hale Second XI | 0.829 |
| 20 | Heath Row v Ipsden | Heath End v Ipsden | 0.833 |
| 51 | Phoenix v Martretes | Phoenix v Masters | 0.833 |
| 27 | Biscuit Factory player statistics | Biscuit Factory Cricket Club player statistics | 0.835 |
| 33 | Wycombe Alexandra v Beethoven (London) | Wycombe Alexandra v Brethoven | 0.836 |
| 60 | Oxton First XI player statistics | Oxton player statistics | 0.836 |
| 49 | Mr G H Ling's XI v Cheadle | Mr GH Lloyd's XI v Cheadle | 0.84 |
| 33 | St. Mark's Choir v Little Marlow | St Mark's Choir Bourne End v Little Marlow | 0.845 |
| 3 | Houghton Married v Houghton Single | Houghton Married v Single | 0.847 |
| 49 | Stockport Great Moor v Summer | Stockport Great Moor v Strines | 0.847 |
| 26 | Bradfield v A. Sutton's XI | Milfield v A Sutton's XI | 0.851 |
| 46 | Stockport Second XI v Werneth Second XI | Stockport v Werneth Second XI | 0.853 |
| 56 | Lads' Club Second XI v St Thomas' Athletic | Lane End Second XI v St Thomas' Athletic | 0.861 |
| 55 | Liverpool Second XI v Rock Ferry Second XI | Liverpool v Rock Ferry Second XI | 0.865 |
| 51 | Bramall v Stockport Second XI | Bramall First XI v Stockport Second XI | 0.866 |
| 49 | Lancashire Hill SS v Haughton Wesleyans | Lancaster Hill SS v Haughton Wesleyans First | 0.867 |
| 42 | Assistants v Professors and Demonstrators | New Museums Professors And Demonstrators v Assistants | 0.872 |
| 56 | Reddish Vale v R P Hammond's XI | Reddish Vale v Mr RP Hammond's Team | 0.875 |
| 16 | Reading School player statistics | Reading School First XI player statistics | 0.877 |
| 46 | Levenshulme Second XI v Macclesfield Second XI | Levenshulme v Macclesfield Second XI | 0.878 |
| 60 | Birkenhead Park First XI player statistics | Birkenhead Park player statistics | 0.88 |
| 27 | Royal Berks Seed Establishment player statistics | Royal Berks Seed Establishment Cricket Club player statistics | 0.881 |
| 20 | Biscuit Factory B XI v Causton's Athletic | Biscuit Factory B XI v Clayston's Athletic Loxdon | 0.886 |
| 33 | Berkley's XI v Greaves' XI | Mr Berkley's XI v Mr Greaves' XI | 0.889 |
| 34 | Taplow Station v Bryanston Square | Taplow Station v Baylston-Square | 0.892 |
| 22 | Thames Bank Iron Works v Borough Police | Thames Bank Ironworks v Honour Police | 0.895 |
| 58 | Liverpool player statistics | Liverpool An Eleven player statistics | 0.9 |
| 3 | Silston v Maulden | Silsoe v Maulden | 0.909 |
| 33 | Amersham v Harlesden | Amersham UCC v Harlesden | 0.909 |
| 21 | Newbury v 49th Regimental District | Newbury v 43rd Regimental District | 0.912 |
| 37 | Quarterman's Firm v R Ford's Firm | Mr Quarterman's Firm v Mr R Ford's Firm | 0.912 |
| 46 | Heaton Mersey Second XI v South Manchester Second XI | Heaton Mersey Third XI v South Manchester Second XI | 0.913 |
| 51 | Lancashire-Hill Second XI v Stockport Lads' Club | Lancashire-Hill Second XI v Stockport Lads' Club First XI | 0.913 |
| 59 | Bromborough v Spital | Bromboro' v Spital | 0.919 |
| 34 | Colman Green v Gerrards Cross | Colham Green v Gerrards Cross | 0.931 |
| 9 | Dunstable First XI v Aston Clinton | Dunstable Town First XI v Aston Clinton | 0.932 |
| 59 | Birkenhead Park A player statistics | Birkenhead Park A team player statistics | 0.933 |
| 53 | Lancashire Hill v Harpurhey Wesleyans | Lancashire-Hill BS v Harpurhey Wesleyans | 0.935 |
| 45 | Cambridge Borough Police v Cambridge County Police | Cambridge Borough Police v Cambs County Police | 0.938 |
| 20 | Newbury v C.E. Keyser's XI | Newbury v Mr CE Keyser's XI | 0.939 |
| 2 | F. Gentle's XI v Waterlow's | Mr F Gentle's XI v Waterlow's OC | 0.941 |
| 19 | T.W. Girdlestone's XI v Girdlestoneites (Charterhouse) | Mr TW Girdlestone's XI v Girdlestones (charterhouse) | 0.941 |
| 7 | Hookliffe v Woburn | Hockliffe v Woburn | 0.944 |
| 59 | YMCA v Ravenscroft | YMCA v Raverscroft | 0.944 |
| 48 | Garston v Liverpool 2nd | Garston v Liverpool Second XI | 0.945 |
| 56 | Chorlton A Team v Macclesfield Conservative | Chorlton A Team v Macclesfield Conservative Club | 0.945 |
| 52 | Poynton United v Wood Lane (Adlington) | Poynton United v Wood Lane Addington | 0.946 |
| 21 | Wantage v Ardington | Wantage v Andington | 0.947 |
| 46 | Bollington v Buxton | Bollington v Huxton | 0.947 |
| 49 | St Matthew's v Hanover Second XI | St Matthew's v Hanover Second | 0.949 |

## Surplus model rows on Willis-covered pages (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 4 | Mr Haviland's XI v Luton Villa-Road CO | 18950803 | match information |
| 7 | Houghton v Westoning | 18950812 | match information |
| 8 | Luton Volunteers v Rest Of Battalion | 18950812 | match information |
| 11 | Town Second XI v Carter's | 18950824 | match information |
| 13 | Biscuit Factory Stores Married v Single | 18950518 | match information |
| 14 | All Saints' OC v Boys' Brigade (second Wokingham Company) Second XI | 18950518 | match information |
| 15 | Earley St Peter's fixture update | 18950525 | fixture information |
| 16 | Reading School Second XI player statistics | 18950715 | statistics |
| 18 | Reading Cricket Week | 18950810 | newspaper cuttings |
| 20 | Gentlemen Of Berkshire v Mr CD Rose's XI | 18950816 | match information |
| 22 | Gentlemen Of Berkshire v Mr CD Rose's XI | 18950817 | match information |
| 24 | Abingdon Cricket and Football Club | 18950000 | team information |
| 24 | Abingdon Cricket and Football Club Second XI | 18950000 | team information |
| 24 | Abingdon Cricket and Football Club Second XI player statistics | 18950000 | statistics |
| 24 | Abingdon Cricket and Football Club player statistics | 18950000 | statistics |
| 26 | A Sutton's XI v Unknown | 18950000 | match information |
| 26 | Buckingham v Newtown | 18950000 | match information |
| 26 | Newtown match list | 18950000 | team information |
| 28 | Biscuit Factory player statistics | 18950900 | statistics |
| 28 | Biscuit Factory team aggregates | 18950900 | statistics |
| 28 | Royal Berks Seed Establishment player statistics | 18950900 | statistics |
| 28 | St John's Sunday School Teachers v St Stephen's Sunday School Teachers | 18950918 | match information |
| 28 | Sunningdale School match list | 18950900 | team information |
| 28 | Sunningdale School team aggregates | 18950900 | statistics |
| 29 | Lechlade Cricket Club annual dinner | 18951031 | team information |
| 32 | Wycombe | 18950719 | newspaper cuttings |
| 33 | Bayners XI v Permanent Staff Of The Second Batt Oxford Light Infantry | 18950805 | match information |
| 33 | High Wycombe v Mr E Stevens' XI | 18950803 | match information |
| 33 | Saturday's Fixtures | 18950809 | fixture information |
| 34 | Gerrards Cross v Osborne Stevens & Co | 18950731 | match information |
| 34 | Wycombe Marsh PL | 18950730 | organisation information |
| 35 | Parish Church v Moulsoe | 18950805 | match information |
| 35 | Parish Church v Penny Stratford St Martin | 18950803 | match information |
| 37 | Stokechurch v Shiremill | 18950806 | match information |
| 38 | Marlow v Mr J Monro Walker's XI | 18950824 | match information |
| 38 | Wycombe Bells v Wanderers V Holloway's Boot Operatives OC | 18950824 | match information |
| 39 | Four Veterans v Four Juniors (single Wicket) | 18950826 | match information |
| 39 | Mr W Pearce's (wycombe) XI v Southall | 18950824 | match information |
| 41 | Histon And Impington v Old Higher Grade | 18950802 | match information |
| 41 | Sport and Play Gossip | 18950803 | newspaper cuttings |
| 43 | County v Borough Police | 18950807 | match information |
| 43 | KS Ranjitsinhji | 18950810 | biography |
| 43 | Leading batsmen player statistics | 18950803 | statistics |
| 43 | Sport and Play | 18950810 | newspaper cuttings |
| 46 | Langley v Lane End Highfield | 18950615 | match information |
| 49 | Hollington v Heaton Mersey | 18950727 | match information |
| 50 | Bollington v Heaton Mersey | 18950800 | match information |
| 50 | Castleton v Stockport | 18950727 | match information |
| 50 | GH Ling's XI v Cheshire | 18950800 | match information |
| 50 | Lancashire Hill SS v Haughton Wesleyans First XI | 18950800 | match information |
| 50 | Macclesfield v Poynton | 18950800 | match information |
| 50 | North East Cheshire League | 18950000 | league information |
| 50 | Phoenix v Manchester South End | 18950800 | match information |
| 50 | Reddish Vale v Denton Wesleyans | 18950800 | match information |
| 50 | Saturday's Matches | 18950727 | newspaper cuttings |
| 50 | St Matthew's v Hanover Second XI | 18950800 | match information |
| 50 | St Thomas' Athletic v Norbury Second XI | 18950727 | match information |
| 50 | Stockport Congregational v Reddish St Elisabeth's | 18950727 | match information |
| 50 | Stockport Congregational v Reddish St Elisabeth's Final Tie | 18950727 | match information |
| 50 | Stockport Great Moor v Sirines | 18950727 | match information |
| 50 | Stockport and District Shield Competition | 18950000 | league information |
| 50 | Urmston v Bramall | 18950800 | match information |
| 51 | Macclesfield v Lever-Daulby | 18950800 | match information |
| 51 | St Joseph's v St Thomas' | 18950810 | match information |
| 52 | Bollington Second XI v Bosworth | 18950800 | match information |
| 52 | Bollington v Sandbach | 18950800 | match information |
| 52 | Bramall First XI v Stockport Second XI | 18950800 | match information |
| 52 | Chadle Hulme v Sale Second XI | 18950800 | match information |
| 52 | Hanover Second XI v Heywood's Excelsior Second XI | 18950800 | match information |
| 52 | Hazel Grove v Hazel Grove Tradesmen | 18950800 | match information |
| 52 | Kersal v Heaton Mersey | 18950800 | match information |
| 52 | Lancashire-Hill Second XI v Stockport Lads Club First XI | 18950800 | match information |
| 52 | Macclesfield v Lavenshulme | 18950800 | match information |
| 52 | Phoenix v Martinrigg | 18950800 | match information |
| 52 | St Joseph's Reddish v St Thomas' Hyde | 18950810 | match information |
| 52 | Stockport v Great Moor | 18950800 | match information |
| 52 | Stockport v Little Lever | 18950800 | match information |
| 53 | Harpurhey BS v Haslingden Wesleyans Second XI | 18950817 | match information |
| 53 | Manchester v Cheshire Rolling | 18950817 | match information |
| 54 | Birkenhead Advertiser cricket notes | 18950824 | newspaper cuttings |
| 54 | Bromborough Pool v Police | 18950817 | match information |
| 54 | Ormskirk v Park | 18950817 | match information |
| 54 | Park v Victoria | 18950821 | match information |
| 54 | Victoria v New Brighton | 18950817 | match information |
| 54 | Woodland season summary | 18950000 | team information |
| 55 | Bebington Bible Class v St John's Second XI | 18950821 | match information |
| 55 | Birkenhead Park v Ormskirk | 18950821 | match information |
| 55 | Birkenhead St Mary's v Tranmere Wesley | 18950821 | match information |
| 55 | Birkenhead Victoria v New Brighton | 18950821 | match information |
| 55 | Bromborough Pool v Birkenhead Police | 18950821 | match information |
| 55 | Helsby v Port Sunlight | 18950821 | match information |
| 55 | Liverpool v Rock Ferry | 18950821 | match information |
| 55 | Neston And District v Kirkdale Wesleyans | 18950821 | match information |
| 55 | Oxton v Huyton | 18950821 | match information |
| 55 | Spital v Boughton Hall | 18950821 | match information |
| 55 | Woodland v Kingsley | 18950819 | match information |
| 56 | Hollinwood v Fairfield | 18950824 | match information |
| 57 | Bollington v Fairfield | 18950824 | match information |
| 57 | Cheetham v Levenshulme Second Elevens | 18950824 | match information |
| 57 | Chorlton A Team v Macclesfield Conservatives Club | 18950824 | match information |
| 57 | Didsbury Second XI v Poynton Second XI | 18950824 | match information |
| 57 | Didsbury v Poynton | 18950824 | match information |
| 57 | Lads' Club Second XI v St Thomas' Athletic | 18950824 | match information |
| 57 | Phoenix v Conservatives | 18950824 | match information |
| 57 | Reddish Vale v RP Hammond's Team | 18950824 | match information |
| 57 | Six Works Men's v Stockport Post Office | 18950821 | match information |
| 57 | Stockport Congregationals Second XI v Longsight Second XI | 18950824 | match information |
| 57 | Stockport Second XI v Cheadle Hulme Second XI | 18950824 | match information |
| 57 | Stockport v Cheadle Hulme | 18950824 | match information |
| 58 | Liverpool First XI player statistics | 18950000 | statistics |
| 58 | Liverpool Second XI player statistics | 18950000 | statistics |
| 58 | Liverpool team aggregates | 18950000 | statistics |
| 59 | Fixture list for 14 September 1895 | 18950914 | fixture information |
| 59 | Rock Ferry Second XI brief statistics | 18950000 | statistics |
| 61 | Birkenhead Park player statistics | 18950914 | statistics |
| 61 | Birkenhead Victoria player statistics | 18950914 | statistics |
| 61 | Bootle v Birkenhead Victoria | 18950907 | match information |
| 61 | Cricket Notes | 18950914 | newspaper cuttings |
| 61 | Formby v New Brighton | 18950907 | match information |
| 61 | Liverpool v Oxton | 18950907 | match information |
| 61 | Oxton player statistics | 18950914 | statistics |
| 61 | Rock Ferry player statistics | 18950914 | statistics |
| 61 | Rock Ferry v Cheadle Hulme | 18950907 | match information |
