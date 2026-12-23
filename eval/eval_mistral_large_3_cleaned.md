# Evaluation: mistral_large_3_cleaned vs Willis ground truth

Willis pages covered: 58 (pages 1-61; no claim made about pages outside this range)

- **Willis coverage (recall): 345/377 (91.5%)**
- Exact-key matches: 257; fuzzy-only matches: 88
- Date agreement (matched pairs, both dated): 263/345 (76.2%)
- Content-type agreement (type-blind matches): 347/351 (98.9%)
- Pages-count agreement (matched pairs -- does the model flag the same number of pages this entry spans as Willis does): 283/345 (82.0%)
- Missed Willis rows: 32
- Surplus model rows on Willis-covered pages (review list, NOT false positives -- Willis is partial even within these pages): 129

## Coverage by content type

| Content type | Matched | Total | Coverage |
|---|---:|---:|---:|
| biography | 1 | 1 | 100.0% |
| match information | 301 | 328 | 91.8% |
| newspaper cuttings | 2 | 2 | 100.0% |
| player information | 1 | 1 | 100.0% |
| statistics | 38 | 39 | 97.4% |
| team information | 2 | 6 | 33.3% |

## Missed Willis rows (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 17 | Biscuit Factory B XI v White Cross (Basingstoke) | 18950727 | match information |
| 20 | Newbury v C.E. Keyser's XI | 18950816 | match information |
| 26 | Burghclere v Newtown | 18950000 | match information |
| 26 | Stockcross match list | 18950000 | team information |
| 28 | St. John's Teachers v St. Stephen's Teachers | 18950918 | match information |
| 33 | Rayners XI v Permanent Staff of the 3rd Batt. Oxford Light Infantry | 18950805 | match information |
| 35 | Parish Church Institute v Fenny Stratford | 18950803 | match information |
| 35 | Parish Church Institute v Moulson | 18950805 | match information |
| 37 | Pine Apple v King's Head | 18950805 | match information |
| 37 | Quarterman's Firm v R Ford's Firm | 18950808 | match information |
| 37 | Stokenchurch v Skirmett | 18950806 | match information |
| 39 | Master H Penton's XI v Hedgerley Home | 18950822 | match information |
| 40 | Sutton v Haddenham | 18950727 | match information |
| 41 | Histon and Impington v A Team of the Old Higher Grade | 18950700 | match information |
| 46 | Langley v Leek Highfield | 18950615 | match information |
| 49 | Bollington v Heaton Mersey | 18950727 | match information |
| 49 | Castleton v Stockport | 18950727 | match information |
| 49 | Mr G H Ling's XI v Cheadle | 18950727 | match information |
| 51 | Macclesfield v Levenshulme | 18950810 | match information |
| 53 | Lancashire Hill Second XI v Harpurhey Wesleyans Second XI | 18950817 | match information |
| 53 | Manchester v Cheadle Hulme | 18950817 | match information |
| 54 | Birkenhead Park v Birkenhead Victoria | 18950821 | match information |
| 54 | Birkenhead Park v Ormskirk | 18950817 | match information |
| 54 | Birkenhead Victoria v New Brighton | 18950817 | match information |
| 54 | Bromborough Pool v Birkenhead Police | 18950817 | match information |
| 56 | Bollington v Fairfield | 18950824 | match information |
| 57 | Phoenix Second XI v Moseley Second XI | 18950824 | match information |
| 57 | Phoenix v Cornbrook | 18950824 | match information |
| 58 | Birkenhead Victoria team aggregates | 18950901 | team information |
| 58 | Liverpool team aggregates | 18950901 | team information |
| 58 | Northern team aggregates | 18950901 | team information |
| 60 | Birkenhead Park "A" Team player statistics | 18950901 | statistics |

## Fuzzy matches below 0.95 similarity (review)

| Page | Willis | Model | Similarity |
|---:|---|---|---:|
| 59 | Birkenhead Park A player statistics | Park A team player statistics | 0.75 |
| 17 | Heath End v McIlroy's (Reading) | Heath End v Mcilroy's | 0.8 |
| 52 | Poynton United v Wood Lane (Adlington) | Poynton United v Wood Lane | 0.812 |
| 39 | W Pearce's (Wycombe) XI v Southall | W Pearce's XI v Southall | 0.821 |
| 43 | County of Cambridge Police v Borough Police | County Police v Borough Police | 0.822 |
| 51 | St Joseph's (Reddish) v St Thomas' (Hyde) | St Joseph's Handen v St Thomas' (hyde) | 0.827 |
| 17 | Heath End v St. Laurence's (Reading) | Heath End v St Laurence's | 0.828 |
| 51 | Cheadle Hulme Second XI v Sale Second XI | Cheadle Hulme v Hale Second XI | 0.829 |
| 14 | All Saints' v Boys' Brigade | All Saints' v Boys' Brigade Second XI | 0.833 |
| 20 | Heath Row v Ipsden | Heath End v Ipsden | 0.833 |
| 51 | Phoenix v Martretes | Phoenix v Masters | 0.833 |
| 33 | Wycombe Alexandra v Beethoven (London) | Wycombe Alexandra v Brethoven | 0.836 |
| 60 | Oxton First XI player statistics | Oxton player statistics | 0.836 |
| 49 | Lancashire Hill SS v Haughton Wesleyans | Lancaster Hill SS v Haughton Wesleyans First XI | 0.837 |
| 33 | St. Mark's Choir v Little Marlow | St Mark's Choir Bourne End v Little Marlow | 0.845 |
| 4 | Houghton Married v Single | Houghton Married v Houghton Single | 0.847 |
| 49 | Stockport Great Moor v Summer | Stockport Great Moor v Strines | 0.847 |
| 20 | Gentlemen of Berkshire v C.D. Rose's XI | Gentlemen Of Berkshire v F Gentle's XI | 0.849 |
| 26 | Bradfield v A. Sutton's XI | Milfield v A Sutton's XI | 0.851 |
| 56 | Lads' Club Second XI v St Thomas' Athletic | Lane End Second XI v St Thomas' Athletic | 0.861 |
| 60 | Rock Ferry First XI player statistics | Rock Ferry player statistics | 0.862 |
| 51 | Bramall v Stockport Second XI | Bramall First XI v Stockport Second XI | 0.866 |
| 57 | Reddish St Joseph's v Hyde St Thomas' | St Joseph's v Hyde St Thomas' | 0.871 |
| 42 | Assistants v Professors and Demonstrators | New Museums Professors And Demonstrators v Assistants | 0.872 |
| 46 | Levenshulme Second XI v Macclesfield Second XI | Levenshulme v Macclesfield Second XI | 0.878 |
| 60 | Birkenhead Park First XI player statistics | Birkenhead Park player statistics | 0.88 |
| 14 | Abbey Wharf v Caversham B XI | Abbey Wharf v Caversham Second XI | 0.885 |
| 54 | Worcestershire v Cheshire | Cheshire v Worcester | 0.889 |
| 54 | Mr Wynne's XI v Mr Griffith's XI | Wynne's XI v Griffith's XI | 0.889 |
| 34 | Taplow Station v Bryanston Square | Taplow Station v Baylston-Square | 0.892 |
| 60 | Birkenhead Victoria First XI player statistics | Birkenhead Victoria player statistics | 0.892 |
| 56 | Reddish Vale v R P Hammond's XI | Reddish Vale v R P Hammond's Team | 0.903 |
| 3 | Silston v Maulden | Silsoe v Maulden | 0.909 |
| 20 | Avondale v Oxford-Road | Ayondale v Oxford Road | 0.909 |
| 22 | Thames Bank Iron Works v Borough Police | Thames Bank Iron Works v Honour Police | 0.909 |
| 21 | Newbury v 49th Regimental District | Newbury v 43rd Regimental District | 0.912 |
| 46 | Heaton Mersey Second XI v South Manchester Second XI | Heaton Mersey Third XI v South Manchester Second XI | 0.913 |
| 51 | Lancashire-Hill Second XI v Stockport Lads' Club | Lancashire-Hill Second XI v Stockport Lads' Club First XI | 0.913 |
| 20 | Biscuit Factory B XI v Causton's Athletic | Biscuit Factory Second XI v Causton's Athletic | 0.918 |
| 59 | Bromborough v Spital | Bromboro' v Spital | 0.919 |
| 34 | Colman Green v Gerrards Cross | Colham Green v Gerrards Cross | 0.931 |
| 9 | Dunstable First XI v Aston Clinton | Dunstable Town First XI v Aston Clinton | 0.932 |
| 26 | Stockcross v Chieveley | Stockcross v Chilverley | 0.933 |
| 53 | Lancashire Hill v Harpurhey Wesleyans | Lancashire-Hill BS v Harpurhey Wesleyans | 0.935 |
| 18 | Reading v C.E. Keyser's XI | Reading v C E Keymer's XI | 0.936 |
| 45 | Cambridge Borough Police v Cambridge County Police | Cambridge Borough Police v Cambs County Police | 0.938 |
| 19 | T.W. Girdlestone's XI v Girdlestoneites (Charterhouse) | T W Girdlestone's XI v Girdlestones Charterhouse | 0.939 |
| 38 | Wycombe Belle Vue Wanderers v Holloway's Boot Operatives CC | Wycombe Bells Wanderers v Holloway's Boot Operatives | 0.943 |
| 7 | Hookliffe v Woburn | Hockliffe v Woburn | 0.944 |
| 59 | YMCA v Ravenscroft | YMCA v Raverscroft | 0.944 |
| 48 | Garston v Liverpool 2nd | Garston v Liverpool Second XI | 0.945 |
| 56 | Chorlton A Team v Macclesfield Conservative | Chorlton A Team v Macclesfield Conservative Club | 0.945 |
| 56 | Seymour Mead's v Stockport Post Office | Sayyour Mead's v Stockport Post Office | 0.946 |
| 21 | Wantage v Ardington | Wantage v Andington | 0.947 |
| 46 | Bollington v Buxton | Bollington v Huxton | 0.947 |
| 56 | Didsbury Second XI v Poynton Second XI | Dunsbury Second XI v Poynton Second XI | 0.947 |

## Surplus model rows on Willis-covered pages (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 7 | Houghton v Westoning | 18950812 | match information |
| 8 | Luton Volunteers v Rest Of Battalion | 18950800 | match information |
| 11 | Dunstable Volunteers players | 18950800 | player information |
| 17 | Biscuit Factory Second XI v White Cross | 18950727 | match information |
| 18 | Reading v Godalming | 18950810 | match information |
| 18 | Reading v Hounslow Garrison | 18950809 | match information |
| 18 | Sunningdale School team aggregates | 18950000 | statistics |
| 19 | Sunningdale School team aggregates | 18950000 | statistics |
| 19 | T W Girdlestone's XI team aggregates | 18950000 | statistics |
| 20 | Newbury v F Gentle's XI | 18950816 | match information |
| 24 | Abingdon team aggregates | 18950000 | statistics |
| 26 | Buckingham v Newtown | 18950900 | match information |
| 26 | Newtown team aggregates | 18950000 | statistics |
| 27 | Royal Berks Seed Establishment team aggregates | 18950000 | statistics |
| 28 | Biscuit Factory player statistics | 18950000 | statistics |
| 28 | Biscuit Factory team aggregates | 18950000 | statistics |
| 28 | Royal Berks Seed Establishment player statistics | 18950000 | statistics |
| 28 | Royal Berks Seed Establishment team aggregates | 18950000 | statistics |
| 28 | St John's Sunday School Teachers v St Stephen's Sunday School Teachers | 18950918 | match information |
| 28 | Sunningdale School team aggregates | 18950000 | statistics |
| 29 | Lechlade Cricket Club annual dinner | 18951031 | newspaper cuttings |
| 30 | Maidenhead team aggregates | 18950000 | statistics |
| 33 | Bayners XI v Permanent Staff Of The Second Batt Oxford Light Infantry | 18950805 | match information |
| 34 | Gerrards Cross v Osborne Stevens & Co | 18950731 | match information |
| 34 | Wycombe Marsh | 18950730 | organisation information |
| 35 | Parish Church v Moulsoe | 18950805 | match information |
| 35 | Parish Church v Penny Stratford St Martin | 18950803 | match information |
| 37 | Fine Apple v King's Head | 18950805 | match information |
| 37 | Quarterman's Firm v Ford's Firm | 18950808 | match information |
| 37 | Stokechurch v Shiremill | 18950806 | match information |
| 39 | H Penton's XI v Hedgerley Home | 18950823 | match information |
| 40 | Hoare's Sutton XI v Haddenham XII | 18950727 | match information |
| 41 | Cambridge County team aggregates | 18950800 | statistics |
| 41 | Cambridge County v Hunts | 18950731 | match information |
| 41 | Cambridge County v MCC And Ground | 18950731 | match information |
| 41 | Histon And Impington v Old Higher Grade | 18950800 | match information |
| 41 | Sawston v Old Higher Grade | 18950727 | match information |
| 43 | K S Ranjitsinhji | 18950000 | biography |
| 43 | Leading batsmen averages | 18950800 | statistics |
| 46 | Langley v Lane End Highfield | 18950615 | match information |
| 49 | Castleton v Stockport | 18950800 | newspaper cuttings |
| 49 | G H Lloyd's XI v Cheadle | 18950727 | match information |
| 49 | Hollington v Heaton Mersey | 18950727 | match information |
| 50 | Bollington v Heaton Mersey | 18950800 | match information |
| 50 | G H Ling's XI v Cheshire | 18950800 | match information |
| 50 | Lancashire Hill SS v Haughton Wesleyans First XI | 18950800 | match information |
| 50 | Macclesfield v Poynton | 18950800 | match information |
| 50 | Phoenix v Manchester South End | 18950800 | match information |
| 50 | Reddish Vale v Denton Wesleyans | 18950800 | match information |
| 50 | St Matthew's v Hanover Second XI | 18950800 | match information |
| 50 | St Thomas' Athletic v Norbury Second XI | 18950727 | match information |
| 50 | Stockport Congregational v Raddish St Elisabeth's | 18950727 | match information |
| 50 | Stockport Great Moor v Sirines | 18950727 | match information |
| 50 | Urmston v Bramall | 18950800 | match information |
| 51 | Hanover First XI v Heywood's Excelsior First XI | 18950800 | match information |
| 51 | Macclesfield v Lever-Daulby | 18950800 | match information |
| 52 | Bollington Second XI v Bosworth | 18950800 | match information |
| 52 | Bollington v Sandbach | 18950800 | match information |
| 52 | Bramall First XI v Stockport Second XI | 18950800 | match information |
| 52 | Chadle Hulme v Sale Second XI | 18950800 | match information |
| 52 | Hanover Second XI v Heywood's Excelsior Second XI | 18950800 | match information |
| 52 | Hazel Grove v Hazel Grove Tradesmen | 18950800 | match information |
| 52 | Kersal v Heaton Mersey | 18950800 | match information |
| 52 | Lancashire Hill Second XI v Stockport Lads' Club First XI | 18950800 | match information |
| 52 | Macclesfield v Lavenshulme | 18950800 | match information |
| 52 | Phoenix v Martinrigg | 18950800 | match information |
| 52 | St Joseph's v St Thomas' | 18950810 | match information |
| 52 | Stockport v Great Moor | 18950800 | match information |
| 52 | Stockport v Little Lever | 18950800 | match information |
| 53 | Harpurhey BS v Haslingden Wesleyans Second XI | 18950800 | match information |
| 53 | Manchester v Cheshire Rolling | 18950800 | match information |
| 54 | Birkenhead | 18950000 | newspaper cuttings |
| 54 | Bromhro Pool v Police First XI | 18950817 | match information |
| 54 | Ormskirk v Park | 18950817 | match information |
| 54 | Park v Victoria | 18950821 | match information |
| 54 | Victoria v New Brighton | 18950817 | match information |
| 55 | All Saints' v Wesleyites | 18950817 | match information |
| 55 | Birkenhead Park v Ormskirk | 18950800 | match information |
| 55 | Birkenhead St Mary's v Tranmere Wesley | 18950817 | match information |
| 55 | Birkenhead Victoria v New Brighton | 18950800 | match information |
| 55 | Bromborough Pool v Birkenhead Police | 18950817 | match information |
| 55 | Helsby v Port Sunlight | 18950817 | match information |
| 55 | Liverpool v Rock Ferry | 18950800 | match information |
| 55 | Neston And District v Kirkdale Wesleyans | 18950817 | match information |
| 55 | Oxton v Huyton | 18950800 | match information |
| 55 | Spital v Boughton Hall | 18950800 | match information |
| 55 | Woodland v Kingsley | 18950819 | match information |
| 56 | Hollinwood v Fairfield | 18950800 | match information |
| 57 | Bollington v Fairfield | 18950800 | match information |
| 57 | Cheetham v Levenshulme Second XI | 18950800 | match information |
| 57 | Chorlton v Macclesfield Conservatives | 18950800 | match information |
| 57 | Didsbury Second XI v Poynton Second XI | 18950800 | match information |
| 57 | Didsbury v Poynton | 18950824 | match information |
| 57 | Lads' Club Second XI v St Thomas' Athletic | 18950800 | match information |
| 57 | Phoenix v Conservatives | 18950824 | match information |
| 57 | Reddish Vale v R P Hammond's XI | 18950824 | match information |
| 57 | Sixworks Men's v Stockport Post Office | 18950821 | match information |
| 57 | St Joseph's team aggregates | 18950000 | statistics |
| 57 | Stockport Congregationals Second XI v Longsight Second XI | 18950824 | match information |
| 57 | Stockport Second XI v Cheadle Hulme Second XI | 18950824 | match information |
| 57 | Stockport v Cheadle Hulme | 18950824 | match information |
| 58 | Birkenhead Victoria team aggregates | 18950000 | statistics |
| 58 | Liverpool team aggregates | 18950000 | statistics |
| 58 | Northern team aggregates | 18950000 | statistics |
| 59 | Birkenhead Park team aggregates | 18950000 | statistics |
| 59 | Birkenhead Victoria First XI team aggregates | 18950000 | statistics |
| 59 | Oxton team aggregates | 18950000 | statistics |
| 59 | Rock Ferry Second XI player statistics | 18950000 | statistics |
| 59 | Rock Ferry Second XI team aggregates | 18950000 | statistics |
| 59 | Rock Ferry team aggregates | 18950000 | statistics |
| 59 | St Aidan's team aggregates | 18950000 | statistics |
| 60 | Birkenhead Victoria team aggregates | 18950000 | statistics |
| 60 | Oxton Second XI team aggregates | 18950000 | statistics |
| 60 | Oxton team aggregates | 18950000 | statistics |
| 60 | Rock Ferry Second XI team aggregates | 18950000 | statistics |
| 60 | Rock Ferry team aggregates | 18950000 | statistics |
| 61 | Birkenhead | 18950000 | newspaper cuttings |
| 61 | Birkenhead Park player statistics | 18950000 | statistics |
| 61 | Birkenhead Park team aggregates | 18950000 | statistics |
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
