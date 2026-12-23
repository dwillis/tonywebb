# Evaluation: nemotron_3_super_cleaned vs Willis ground truth

Willis pages covered: 58 (pages 1-61; no claim made about pages outside this range)

- **Willis coverage (recall): 323/377 (85.7%)**
- Exact-key matches: 238; fuzzy-only matches: 85
- Date agreement (matched pairs, both dated): 220/323 (68.1%)
- Content-type agreement (type-blind matches): 326/326 (100.0%)
- Pages-count agreement (matched pairs -- does the model flag the same number of pages this entry spans as Willis does): 262/323 (81.1%)
- Missed Willis rows: 54
- Surplus model rows on Willis-covered pages (review list, NOT false positives -- Willis is partial even within these pages): 108

## Coverage by content type

| Content type | Matched | Total | Coverage |
|---|---:|---:|---:|
| biography | 1 | 1 | 100.0% |
| match information | 296 | 328 | 90.2% |
| newspaper cuttings | 0 | 2 | 0.0% |
| player information | 1 | 1 | 100.0% |
| statistics | 25 | 39 | 64.1% |
| team information | 0 | 6 | 0.0% |

## Missed Willis rows (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 3 | Houghton Married v Houghton Single | 18950805 | match information |
| 11 | Dunstable Second XI v Carter's | 18950824 | match information |
| 13 | Biscuit Factory Stores Married v Biscuit Factory Stores Single | 18950518 | match information |
| 16 | Reading School match list | 18950802 | team information |
| 16 | Reading School team aggregates | 18950715 | statistics |
| 17 | Biscuit Factory B XI v White Cross (Basingstoke) | 18950727 | match information |
| 24 | Abingdon player statistics | 18950000 | statistics |
| 25 | Newbury match list | 18950000 | team information |
| 26 | Burghclere v Newtown | 18950000 | match information |
| 26 | Speen player statistics | 18950000 | statistics |
| 26 | Stockcross match list | 18950000 | team information |
| 26 | Stockcross team aggregates | 18950000 | statistics |
| 28 | St. John's Teachers v St. Stephen's Teachers | 18950918 | match information |
| 29 | Lechlade team aggregates | 18950000 | statistics |
| 33 | Rayners XI v Permanent Staff of the 3rd Batt. Oxford Light Infantry | 18950805 | match information |
| 35 | Parish Church Institute v Fenny Stratford | 18950803 | match information |
| 35 | Parish Church Institute v Moulson | 18950805 | match information |
| 37 | Stokenchurch v Skirmett | 18950806 | match information |
| 38 | Wycombe Belle Vue Wanderers v Holloway's Boot Operatives CC | 18950824 | match information |
| 41 | Cambridge | 18950803 | newspaper cuttings |
| 41 | Histon and Impington v A Team of the Old Higher Grade | 18950700 | match information |
| 42 | Assistants v Professors and Demonstrators | 18950810 | match information |
| 43 | Cambridge | 18950810 | newspaper cuttings |
| 43 | County of Cambridge Police v Borough Police | 18950803 | match information |
| 46 | Langley v Leek Highfield | 18950615 | match information |
| 49 | Bollington v Heaton Mersey | 18950727 | match information |
| 49 | Castleton v Stockport | 18950727 | match information |
| 49 | Mr G H Ling's XI v Cheadle | 18950727 | match information |
| 51 | Macclesfield v Levenshulme | 18950810 | match information |
| 52 | Poynton United v Wood Lane (Adlington) | 18950810 | match information |
| 53 | Grey Horse v New Zealand Chief | 18950817 | match information |
| 53 | Lancashire Hill Second XI v Harpurhey Wesleyans Second XI | 18950817 | match information |
| 53 | Manchester v Cheadle Hulme | 18950817 | match information |
| 54 | Birkenhead Park v Birkenhead Victoria | 18950821 | match information |
| 54 | Birkenhead Park v Ormskirk | 18950817 | match information |
| 54 | Birkenhead Victoria v New Brighton | 18950817 | match information |
| 54 | Helsby v Port Sunlight | 18950817 | match information |
| 54 | Mr Wynne's XI v Mr Griffith's XI | 18950817 | match information |
| 55 | Liverpool Second XI v Rock Ferry Second XI | 18950817 | match information |
| 56 | Bollington v Fairfield | 18950824 | match information |
| 57 | Phoenix Second XI v Moseley Second XI | 18950824 | match information |
| 57 | Phoenix v Cornbrook | 18950824 | match information |
| 58 | Birkenhead Victoria team aggregates | 18950901 | team information |
| 58 | Formby team aggregates | 18950000 | statistics |
| 58 | Liverpool team aggregates | 18950901 | team information |
| 58 | Northern team aggregates | 18950901 | team information |
| 58 | Prescot team aggregates | 18950000 | statistics |
| 60 | Birkenhead Park "A" Team player statistics | 18950901 | statistics |
| 60 | Birkenhead Park First XI player statistics | 18950901 | statistics |
| 60 | Birkenhead Victoria First XI player statistics | 18950901 | statistics |
| 60 | Oxton First XI player statistics | 18950901 | statistics |
| 60 | Oxton Second XI player statistics | 18950901 | statistics |
| 60 | Rock Ferry First XI player statistics | 18950901 | statistics |
| 60 | Rock Ferry Second XI player statistics | 18950901 | statistics |

## Fuzzy matches below 0.95 similarity (review)

| Page | Willis | Model | Similarity |
|---:|---|---|---:|
| 11 | Dunstable Second XI v Caddington | Town Second XI v Caddington | 0.814 |
| 56 | Lads' Club Second XI v St Thomas' Athletic | Lane End Second v St Thomas' Athletic | 0.816 |
| 26 | Stockcross v Chieveley | Stockcross v Chilterny | 0.818 |
| 51 | St Joseph's (Reddish) v St Thomas' (Hyde) | St Joseph's Handen v St Thomas' (hyde) | 0.827 |
| 51 | Cheadle Hulme Second XI v Sale Second XI | Cheadle Hulme v Hale Second XI | 0.829 |
| 20 | Heath Row v Ipsden | Heath End v Ipsden | 0.833 |
| 51 | Phoenix v Martretes | Phoenix v Masters | 0.833 |
| 33 | Wycombe Alexandra v Beethoven (London) | Wycombe Alexandra v Brethoven | 0.836 |
| 49 | Lancashire Hill SS v Haughton Wesleyans | Lancaster Hill SS v Haughton Wesleyans First XI | 0.837 |
| 9 | Dunstable First XI v Aston Clinton | Dunstable Town v Aston Clinton | 0.844 |
| 33 | St. Mark's Choir v Little Marlow | St Mark's Choir Bourne End v Little Marlow | 0.845 |
| 46 | Heaton Mersey Second XI v South Manchester Second XI | Heaton Mersey Third v South Manchester Second | 0.845 |
| 49 | Stockport Great Moor v Summer | Stockport Great Moor v Strines | 0.847 |
| 26 | Bradfield v A. Sutton's XI | Milfield v A Sutton's XI | 0.851 |
| 46 | Stockport Second XI v Werneth Second XI | Stockport v Werneth Second XI | 0.853 |
| 36 | Flackwell Heath Second XI v Little Marlow | Flackwell Heath v Little Marlow | 0.861 |
| 51 | Bramall v Stockport Second XI | Bramall First XI v Stockport Second XI | 0.866 |
| 46 | Levenshulme Second XI v Macclesfield Second XI | Levenshulme v Macclesfield Second XI | 0.878 |
| 4 | Haviland's XI v Luton Villa Road | Haviland's XL v Luton Villa-Road C O | 0.879 |
| 54 | Worcestershire v Cheshire | Cheshire v Worcester | 0.889 |
| 34 | Taplow Station v Bryanston Square | Taplow Station v Baylston-Square | 0.892 |
| 22 | Thames Bank Iron Works v Borough Police | Thames Bank Ironworks v Honour Police | 0.895 |
| 56 | Reddish Vale v R P Hammond's XI | Reddish Vale v R P Hammond's Team | 0.903 |
| 3 | Silston v Maulden | Silsoe v Maulden | 0.909 |
| 5 | LCR Thring | L C R Thring | 0.909 |
| 33 | Amersham v Harlesden | Amersham UCC v Harlesden | 0.909 |
| 21 | Newbury v 49th Regimental District | Newbury v 43rd Regimental District | 0.912 |
| 54 | Bromborough Pool v Birkenhead Police | Birkenhead Police v Bromhro Pool | 0.912 |
| 51 | Lancashire-Hill Second XI v Stockport Lads' Club | Lancashire-Hill Second XI v Stockport Lads' Club First XI | 0.913 |
| 56 | Didsbury Second XI v Poynton Second XI | Didsbury Second v Poynton Second | 0.914 |
| 56 | Stockport Congregational Second XI v Longsight Third XI | Stockport Congregational Second v Loughsight Third | 0.914 |
| 19 | T.W. Girdlestone's XI v Girdlestoneites (Charterhouse) | T W Girdlestone's XI v Gindlestones Charterhouse | 0.918 |
| 52 | Poynton Second XI v Great Moor Second XI | Poynton Second v Great Moor Second | 0.919 |
| 59 | Bromborough v Spital | Bromboro' v Spital | 0.919 |
| 46 | Bramall v Bowdon Second XI | Bramhall v Bowdon Second | 0.92 |
| 56 | Stockport Second XI v Cheadle Hulme Second XI | Stockport Second v Cheadle Hulme Second | 0.929 |
| 55 | St Mary's Second XI v Tranmere Wesley Second XI | St Mary's Second v Tranmere Wesley Second | 0.93 |
| 34 | Colman Green v Gerrards Cross | Colham Green v Gerrards Cross | 0.931 |
| 59 | Birkenhead Park A player statistics | Birkenhead Park A team player statistics | 0.933 |
| 53 | Lancashire Hill v Harpurhey Wesleyans | Lancashire-Hill BS v Harpurhey Wesleyans | 0.935 |
| 18 | Reading v C.E. Keyser's XI | Reading v C E Keymer's XI | 0.936 |
| 45 | Cambridge Borough Police v Cambridge County Police | Cambridge Borough Police v Cambs County Police | 0.938 |
| 4 | Houghton Married v Single | Houghton CC Married v Single | 0.943 |
| 57 | Reddish St Joseph's v Hyde St Thomas' | Maddish St Joseph's v Hyde St Thomas' | 0.943 |
| 7 | Hookliffe v Woburn | Hockliffe v Woburn | 0.944 |
| 59 | YMCA v Ravenscroft | YMCA v Raverscroft | 0.944 |
| 48 | Garston v Liverpool 2nd | Garston v Liverpool Second XI | 0.945 |
| 56 | Chorlton A Team v Macclesfield Conservative | Chorlton A Team v Macclesfield Conservative Club | 0.945 |
| 19 | T.W. Girdlestone's XI player statistics | Mr T. W. Girdlestone's XI player statistics | 0.947 |
| 21 | Wantage v Ardington | Wantage v Andington | 0.947 |
| 46 | Bollington v Buxton | Bollington v Huxton | 0.947 |
| 50 | Reddish St Joseph's v Union Street Hyde | Raddish St Joseph's v Union-Street Hyde | 0.947 |
| 57 | Langley v Bollington Second XI | Langley v Bollington Second | 0.947 |

## Surplus model rows on Willis-covered pages (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 3 | Houghton CC : Married v Single | 18950805 | match information |
| 7 | Houghton v Westoning | 18950812 | match information |
| 8 | Luton Volunteers v Rest Of Battalion | 18950800 | match information |
| 11 | Town Second XI v Carter's | 18950824 | match information |
| 13 | Biscuit Factory Stores Married v Single | 18950518 | match information |
| 17 | Biscuit Factory v White Cross | 18950727 | match information |
| 18 | Reading v Godalming | 18950810 | match information |
| 18 | Reading v Hounslow Garrison | 18950809 | match information |
| 24 | Abingdon Cricket and Football Club Second XI player statistics | 18950000 | statistics |
| 24 | Abingdon Cricket and Football Club Second XI team aggregates | 18950000 | statistics |
| 24 | Abingdon Cricket and Football Club player statistics | 18950000 | statistics |
| 24 | Abingdon Cricket and Football Club team aggregates | 18950000 | statistics |
| 25 | Newbury | 18950900 | team information |
| 26 | Buckingham v Newtown | 18950000 | match information |
| 26 | Speen C.C. team aggregates | 18950000 | statistics |
| 27 | N.C. Officers and Men's XI team aggregates | 18950000 | statistics |
| 27 | Royal Berks Seed Establishment team aggregates | 18950000 | statistics |
| 28 | Biscuit Factory | 18950000 | team information |
| 28 | Biscuit Factory Cricket Club player statistics | 18950000 | statistics |
| 28 | Biscuit Factory Cricket Club team aggregates | 18950000 | statistics |
| 28 | Royal Berks Seed Establishment | 18950000 | team information |
| 28 | Royal Berks Seed Establishment player statistics | 18950000 | statistics |
| 28 | Royal Berks Seed Establishment team aggregates | 18950000 | statistics |
| 28 | St John's Sunday School Teachers v St Stephen's Sunday School Teachers | 18950918 | match information |
| 28 | Sunningdale School | 18950000 | team information |
| 28 | Sunningdale School team aggregates | 18950000 | statistics |
| 33 | Bayners XI v Permanent Staff Of The Second Batt Oxford Light Infantry | 18950805 | match information |
| 34 | Gerrards Cross v Osborne Stevens & Co | 18950731 | match information |
| 35 | Parish Church v Moulsoe | 18950805 | match information |
| 35 | Parish Church v Penny Stratford S Martin | 18950803 | match information |
| 37 | Stokechurch v Shiremill | 18950806 | match information |
| 38 | Wycombe Bells v Wanderers V Holloway's Boot Operatives | 18950824 | match information |
| 41 | Histon And Impington v Old Higher Grade | 18950000 | match information |
| 42 | New Museums v Assistants | 18950810 | match information |
| 43 | County v Borough Police | 18950807 | match information |
| 43 | Kumar Shri Ranjitsinhji | 18950000 | biography |
| 46 | Langley v Lane End Highfield | 18950615 | match information |
| 49 | G H Lloyd's XI v Cheadle | 18950000 | match information |
| 49 | Hollington v Heaton Mersey | 18950000 | match information |
| 50 | Bollington v Heaton Mersey | 18950800 | match information |
| 50 | G H Ling's XI v Cheshire | 18950800 | match information |
| 50 | Lancashire Hill S S v Haughton Wesleyans First | 18950800 | match information |
| 50 | Macclesfield v Poynton | 18950800 | match information |
| 50 | Phoenix v Manchester South End | 18950800 | match information |
| 50 | Reddish Vale v Denton Wesleyans | 18950800 | match information |
| 50 | St Matthew's v Hanover Second | 18950800 | match information |
| 50 | St Thomas' Athletic v Norbury Second | 18950800 | match information |
| 50 | Stockport Congregational v Reddish St Elisabeth's | 18950727 | match information |
| 50 | Stockport Great Moor v Sirines | 18950727 | match information |
| 50 | Urmston v Bramall | 18950800 | match information |
| 51 | Macclesfield v Lever-Daulby | 18950000 | match information |
| 52 | Bollington Second v Bosworth | 18950800 | match information |
| 52 | Bollington v Sandbach | 18950800 | match information |
| 52 | Bramall First v Stockport Second | 18950800 | match information |
| 52 | Chadle Hulme v Sale (second Elevens) | 18950800 | match information |
| 52 | Hanover Second v Heywood's Excelsior Second | 18950800 | match information |
| 52 | Hazel Grove v Hazel Grove Tradesmen | 18950800 | match information |
| 52 | Kersal v Hanovor Mershy | 18950800 | match information |
| 52 | Lancashire-Hill Second v Stockport Lads' Club First | 18950800 | match information |
| 52 | Macclesfield v Lavenshulme | 18950800 | match information |
| 52 | Phoenix v Martinrigg | 18950800 | match information |
| 52 | St Joseph's (reddish) v St Thomas' (hyde) | 18950810 | match information |
| 52 | Stockport v Great Moor | 18950800 | match information |
| 52 | Stockport v Little Lever | 18950800 | match information |
| 53 | A Novel Contest | 18950817 | match information |
| 53 | Harpurhey BS v Haslingden Wesleyans Second Team | 18950000 | match information |
| 53 | Manchester v Cheshire Rolling | 18950000 | match information |
| 54 | Bromboro Pool v Birkenhead Victoria | 18950817 | match information |
| 54 | Cheshire Sweet Auburn v Helsby Champions | 18950800 | match information |
| 54 | Holden And Co. v Ormskirk | 18950000 | match information |
| 54 | Ormskirk v Park | 18950817 | match information |
| 54 | Park v Victoria | 18950821 | match information |
| 54 | Victoria v New Brighton | 18950817 | match information |
| 54 | Wynne's Team v Griffith's Team | 18950817 | match information |
| 55 | Bebington Bible Class v St John's Second | 18950817 | match information |
| 55 | Birkenhead Park v Ormskirk | 18950000 | match information |
| 55 | Birkenhead St Mary's v Tranmere Wesley | 18950817 | match information |
| 55 | Birkenhead Victoria v New Brighton | 18950000 | match information |
| 55 | Bromborough Pool v Birkenhead Police | 18950817 | match information |
| 55 | Helsby v Port Sunlight | 18950817 | match information |
| 55 | Liverpool v Rock Ferry | 18950000 | match information |
| 55 | Liverpool v Rock Ferry (second Elevens) | 18950000 | match information |
| 55 | Neston And District v Kirkdale Wesleyans | 18950817 | match information |
| 55 | Oxton v Huyton | 18950000 | match information |
| 55 | Spital v Boughton Hall | 18950000 | match information |
| 55 | Woodland v Kingsley | 18950819 | match information |
| 56 | Hollinwood v Fairfield | 18950000 | match information |
| 57 | Bollington v Fairfield | 18950800 | match information |
| 57 | Cheetham v Levenshulme Second Elevens | 18950800 | match information |
| 57 | Chorlton A Team v Macclesfield Conservatives Club | 18950800 | match information |
| 57 | Didsbury Second v Poynton Second | 18950800 | match information |
| 57 | Didsbury v Poynton | 18950824 | match information |
| 57 | Lads' Club Second v St Thomas' Athletic | 18950800 | match information |
| 57 | Phoenix v Conservatives | 18950824 | match information |
| 57 | Reddish Vale v R P Hammond's Team | 18950824 | match information |
| 57 | Sixworks Men's v Stockport Post Office | 18950821 | match information |
| 57 | Stockport Congregationals Second v Longsight Second | 18950824 | match information |
| 57 | Stockport Second v Cheadle Hulme Second | 18950824 | match information |
| 57 | Stockport v Cheadle Hulme | 18950824 | match information |
| 59 | Rock Ferry Second XI player statistics | 18950900 | statistics |
| 61 | Birkenhead Victoria team aggregates | 18950914 | statistics |
| 61 | Bootle v Birkenhead Victoria | 18950907 | match information |
| 61 | Formby v New Brighton | 18950907 | match information |
| 61 | Liverpool v Oxton | 18950907 | match information |
| 61 | Oxtonites team aggregates | 18950914 | statistics |
| 61 | Parkites team aggregates | 18950907 | statistics |
| 61 | Rock Ferry v Cheadle Hulme | 18950907 | match information |
| 61 | Rock Ferryites team aggregates | 18950907 | statistics |
