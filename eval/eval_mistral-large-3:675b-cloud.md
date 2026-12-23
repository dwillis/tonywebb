# Evaluation: mistral-large-3:675b-cloud vs Willis ground truth

Willis pages covered: 58 (pages 1-61; no claim made about pages outside this range)

- **Willis coverage (recall): 328/377 (87.0%)**
- Exact-key matches: 230; fuzzy-only matches: 98
- Date agreement (matched pairs, both dated): 245/328 (74.7%)
- Content-type agreement (type-blind matches): 335/337 (99.4%)
- Pages-count agreement (matched pairs -- does the model flag the same number of pages this entry spans as Willis does): 255/328 (77.7%)
- Missed Willis rows: 49
- Surplus model rows on Willis-covered pages (review list, NOT false positives -- Willis is partial even within these pages): 165

## Coverage by content type

| Content type | Matched | Total | Coverage |
|---|---:|---:|---:|
| biography | 1 | 1 | 100.0% |
| match information | 289 | 328 | 88.1% |
| newspaper cuttings | 2 | 2 | 100.0% |
| player information | 1 | 1 | 100.0% |
| statistics | 32 | 39 | 82.1% |
| team information | 3 | 6 | 50.0% |

## Missed Willis rows (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 4 | Haviland's XI v Luton Villa Road | 18950803 | match information |
| 13 | Biscuit Factory Stores Married v Biscuit Factory Stores Single | 18950518 | match information |
| 17 | Biscuit Factory B XI v White Cross (Basingstoke) | 18950727 | match information |
| 18 | Reading v W. Howard Palmer's XI | 18950807 | match information |
| 20 | Gentlemen of Berkshire v C.D. Rose's XI | 18950816 | match information |
| 22 | Gentlemen Of Berkshire v CD Rose's XI | 18950817 | match information |
| 25 | Newbury team aggregates | 18950000 | statistics |
| 26 | Bradfield v A. Sutton's XI | 18950907 | match information |
| 26 | Burghclere v Newtown | 18950000 | match information |
| 26 | Stockcross team aggregates | 18950000 | statistics |
| 27 | 49th Regimental District team aggregates | 18950000 | statistics |
| 27 | Biscuit Factory team aggregates | 18950000 | statistics |
| 28 | St. John's Teachers v St. Stephen's Teachers | 18950918 | match information |
| 33 | High Wycombe v E. Stevens' XI | 18950803 | match information |
| 33 | Rayners XI v Permanent Staff of the 3rd Batt. Oxford Light Infantry | 18950805 | match information |
| 35 | Parish Church Institute v Fenny Stratford | 18950803 | match information |
| 35 | Parish Church Institute v Moulson | 18950805 | match information |
| 37 | Pine Apple v King's Head | 18950805 | match information |
| 37 | Stokenchurch v Skirmett | 18950806 | match information |
| 38 | Marlow v J Monro Walker's XI | 18950824 | match information |
| 39 | W Pearce's (Wycombe) XI v Southall | 18950824 | match information |
| 40 | Sutton v Haddenham | 18950727 | match information |
| 41 | Histon and Impington v A Team of the Old Higher Grade | 18950700 | match information |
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
| 57 | Phoenix v Cornbrook | 18950824 | match information |
| 58 | Birkenhead Victoria team aggregates | 18950901 | team information |
| 58 | Formby team aggregates | 18950000 | statistics |
| 58 | Liverpool team aggregates | 18950901 | team information |
| 58 | Northern team aggregates | 18950901 | team information |
| 58 | Prescot team aggregates | 18950000 | statistics |
| 61 | Bebington Bible Class CC v Magazines | 18950907 | match information |
| 61 | Birkenhead St John's v Cedar | 18950907 | match information |
| 61 | Gardeners v Coachmen | 18950911 | match information |
| 61 | Rock Ferry Second XI v Cheadle Hulme Second XI | 18950907 | match information |
| 61 | Spital v Bromborough Pool | 18950907 | match information |
| 61 | Tranmere Wesley v West Derby Second XI | 18950907 | match information |
| 61 | Wallasey v Oxton Second XI | 18950907 | match information |
| 61 | YMCA v Ravenscroft | 18950907 | match information |

## Fuzzy matches below 0.95 similarity (review)

| Page | Willis | Model | Similarity |
|---:|---|---|---:|
| 17 | Heath End v McIlroy's (Reading) | Heath End v Mcilroy's | 0.8 |
| 26 | Stockcross v Chieveley | Stockcross v Chilterny | 0.818 |
| 43 | County of Cambridge Police v Borough Police | County Police v Borough Police | 0.822 |
| 17 | Heath End v St. Laurence's (Reading) | Heath End v St Laurence's | 0.828 |
| 51 | Cheadle Hulme Second XI v Sale Second XI | Cheadle Hulme v Hale Second XI | 0.829 |
| 14 | All Saints' v Boys' Brigade | All Saints' OC v Boys' Brigade Second XI | 0.833 |
| 20 | Heath Row v Ipsden | Heath End v Ipsden | 0.833 |
| 51 | Phoenix v Martretes | Phoenix v Masters | 0.833 |
| 33 | Wycombe Alexandra v Beethoven (London) | Wycombe Alexandra v Brethoven | 0.836 |
| 60 | Oxton First XI player statistics | Oxton player statistics | 0.836 |
| 49 | Lancashire Hill SS v Haughton Wesleyans | Lancaster Hill SS v Haughton Wesleyans First XI | 0.837 |
| 36 | Cippenham v Carlton London | Cippenham v Carlton | 0.844 |
| 33 | St. Mark's Choir v Little Marlow | St Mark's Choir Bourne End v Little Marlow | 0.845 |
| 3 | Houghton Married v Houghton Single | Houghton Married v Single | 0.847 |
| 4 | Houghton Married v Single | Houghton Married v Houghton Single | 0.847 |
| 9 | Dunstable First XI v Aston Clinton | Dunstable v Aston Clinton | 0.847 |
| 49 | Stockport Great Moor v Summer | Stockport Great Moor v Strines | 0.847 |
| 46 | Stockport Second XI v Werneth Second XI | Stockport v Werneth Second XI | 0.853 |
| 56 | Lads' Club Second XI v St Thomas' Athletic | Lane End Second XI v St Thomas' Athletic | 0.861 |
| 56 | Reddish Vale v R P Hammond's XI | Reddish Vale v Mr R P Hammond's Team | 0.862 |
| 60 | Rock Ferry First XI player statistics | Rock Ferry player statistics | 0.862 |
| 49 | Mr G H Ling's XI v Cheadle | Mr G H Lloyd's XI v Cheadle | 0.863 |
| 51 | Bramall v Stockport Second XI | Bramall First XI v Stockport Second XI | 0.866 |
| 33 | Berkley's XI v Greaves' XI | Mr Berkley XI v Mr Greaves XI | 0.868 |
| 57 | Reddish St Joseph's v Hyde St Thomas' | St Joseph's v Hyde St Thomas' | 0.871 |
| 42 | Assistants v Professors and Demonstrators | New Museums Professors And Demonstrators v Assistants | 0.872 |
| 16 | Reading School player statistics | Reading School First XI player statistics | 0.877 |
| 46 | Levenshulme Second XI v Macclesfield Second XI | Levenshulme v Macclesfield Second XI | 0.878 |
| 18 | Reading v C.E. Keyser's XI | Reading v Mr C E Keymer's XI | 0.88 |
| 60 | Birkenhead Park "A" Team player statistics | Birkenhead Park player statistics | 0.88 |
| 20 | Biscuit Factory B XI v Causton's Athletic | Biscuit Factory Second XI v Clayston's Athletic | 0.884 |
| 14 | Abbey Wharf v Caversham B XI | Abbey Wharf v Caversham Second XI | 0.885 |
| 54 | Worcestershire v Cheshire | Cheshire v Worcester | 0.889 |
| 60 | Birkenhead Victoria First XI player statistics | Birkenhead Victoria player statistics | 0.892 |
| 60 | Birkenhead Park First XI player statistics | Birkenhead Park Second XI player statistics | 0.894 |
| 3 | Silston v Maulden | Silsoe v Maulden | 0.909 |
| 20 | Avondale v Oxford-Road | Ayondale v Oxford Road | 0.909 |
| 22 | Thames Bank Iron Works v Borough Police | Thames Bank Iron Works v Honour Police | 0.909 |
| 19 | T.W. Girdlestone's XI v Girdlestoneites (Charterhouse) | Mr T W Girdlestone's XI v Girdlestones Charterhouse | 0.911 |
| 21 | Newbury v 49th Regimental District | Newbury v 43rd Regimental District | 0.912 |
| 37 | Quarterman's Firm v R Ford's Firm | Mr Quarterman's Firm v Mr R Ford's Firm | 0.912 |
| 46 | Heaton Mersey Second XI v South Manchester Second XI | Heaton Mersey Third XI v South Manchester Second XI | 0.913 |
| 51 | Lancashire-Hill Second XI v Stockport Lads' Club | Lancashire-Hill Second XI v Stockport Lads' Club First XI | 0.913 |
| 59 | Bromborough v Spital | Bromboro' v Spital | 0.919 |
| 20 | Newbury v C.E. Keyser's XI | Newbury v Mr C E Keyser's XI | 0.92 |
| 34 | Taplow Station v Bryanston Square | Taplow Station v Baylston Square | 0.923 |
| 34 | Colman Green v Gerrards Cross | Colham Green v Gerrards Cross | 0.931 |
| 33 | J. Grenfell's XI v Beaconsfield | Mr J Grenfell XI v Beaconsfield | 0.933 |
| 59 | Birkenhead Park A player statistics | Birkenhead Park A Team player statistics | 0.933 |
| 56 | Didsbury Second XI v Poynton Second XI | Dunesbury Second XI v Poynton Second XI | 0.935 |
| 45 | Cambridge Borough Police v Cambridge County Police | Cambridge Borough Police v Cambs County Police | 0.938 |
| 2 | F. Gentle's XI v Waterlow's | Mr F Gentle's XI v Waterlow's | 0.941 |
| 34 | Wycombe Y.M.C.A. v A. Gray's XI | Wycombe YMCA v Mr A Gray's XI | 0.943 |
| 38 | Wycombe Belle Vue Wanderers v Holloway's Boot Operatives CC | Wycombe Bells Wanderers v Holloway's Boot Operatives | 0.943 |
| 7 | Hookliffe v Woburn | Hockliffe v Woburn | 0.944 |
| 59 | YMCA v Ravenscroft | YMCA v Raverscroft | 0.944 |
| 48 | Garston v Liverpool 2nd | Garston v Liverpool Second XI | 0.945 |
| 56 | Chorlton A Team v Macclesfield Conservative | Chorlton A Team v Macclesfield Conservative Club | 0.945 |
| 52 | Poynton United v Wood Lane (Adlington) | Poynton United v Wood Lane Addington | 0.946 |
| 19 | T.W. Girdlestone's XI player statistics | Mr T W Girdlestone's XI player statistics | 0.947 |
| 20 | London-Street Institute v Co-Operative | London Street Institute v Co Operative | 0.947 |
| 21 | Wantage v Ardington | Wantage v Andington | 0.947 |
| 46 | Bollington v Buxton | Bollington v Huxton | 0.947 |
| 53 | Lancashire Hill v Harpurhey Wesleyans | Lancashire Hill B S v Harpurhey Wesleyans | 0.949 |

## Surplus model rows on Willis-covered pages (review)

| Page | Matchup | Date | Type |
|---:|---|---|---|
| 4 | Mr Haviland's XI v Luton Villa-Road | 18950803 | match information |
| 7 | Houghton v Westoning | 18950812 | match information |
| 8 | Luton Volunteers v Rest Of Battalion | 18950800 | match information |
| 11 | Dunstable Volunteers players | 18950824 | player information |
| 13 | Biscuit Factory Stores Married v Single | 18950518 | match information |
| 15 | Earley St Peter's | 18950525 | fixture information |
| 16 | A T Cliff | 18950000 | biography |
| 16 | E E Todd | 18950000 | biography |
| 16 | F G Clarke | 18950000 | biography |
| 16 | F W Parfitt | 18950000 | biography |
| 16 | H A Turner | 18950000 | biography |
| 16 | J Hodge | 18950000 | biography |
| 16 | P L Mousley | 18950000 | biography |
| 16 | R H Jackson | 18950000 | biography |
| 16 | R H Morris | 18950000 | biography |
| 16 | R H Mousley | 18950000 | biography |
| 16 | Reading School Second XI player statistics | 18950715 | statistics |
| 16 | W Hatt | 18950000 | biography |
| 17 | Biscuit Factory Second XI v White Cross | 18950727 | match information |
| 18 | Reading match list | 18950800 | team information |
| 18 | Reading v Godalming | 18950810 | match information |
| 18 | Reading v Hounslow Garrison | 18950809 | match information |
| 18 | Reading v Mr W Howard Palmer's XI | 18950807 | match information |
| 18 | Sunningdale School team aggregates | 18950000 | statistics |
| 19 | Mr T W Girdlestone's XI team aggregates | 18950000 | statistics |
| 19 | Sunningdale School season information | 18950000 | season information |
| 20 | Gentlemen Of Berkshire v Mr C D Rose's XI | 18950816 | match information |
| 22 | Gentlemen Of Berkshire v Mr C D Rose's XI | 18950817 | match information |
| 24 | Abingdon Second XI match list | 18950000 | team information |
| 24 | Abingdon Second XI player statistics | 18950000 | statistics |
| 24 | Abingdon match list | 18950000 | team information |
| 25 | Newbury 1895 season summary | 18950000 | team information |
| 26 | Buckingham v Newtown | 18950900 | match information |
| 26 | Milfield v Mr A Sutton's XI | 18950907 | match information |
| 26 | Mr A Sutton's XI v Unknown | 18950900 | match information |
| 26 | Newtown match list | 18950000 | team information |
| 27 | 49th Regimental District team aggregates | 18950900 | team information |
| 27 | Biscuit Factory team aggregates | 18950000 | team information |
| 27 | Royal Berks Seed Establishment team information | 18950900 | team information |
| 28 | Biscuit Factory player statistics | 18950000 | statistics |
| 28 | Biscuit Factory team aggregates | 18950000 | statistics |
| 28 | Royal Berks Seed Establishment player statistics | 18950000 | statistics |
| 28 | Royal Berks Seed Establishment team information | 18950000 | team information |
| 28 | St John's Sunday School Teachers v St Stephen's Sunday School Teachers | 18950918 | match information |
| 28 | Sunningdale School team information | 18950000 | team information |
| 29 | Lechlade annual dinner | 18951101 | organisation information |
| 30 | Maidenhead team aggregates | 18951100 | statistics |
| 32 | Bastick Cup Competition final arrangements | 18950727 | fixture information |
| 32 | Church Room v Wheeler End Blue Star | 18950720 | fixture information |
| 32 | St John's match list | 18950800 | team information |
| 32 | St John's v West End United | 18950720 | fixture information |
| 32 | Wycombe Grammar School Past and Present v Wycombe | 18950718 | fixture information |
| 32 | Wycombe Reserves v Borlase School | 18950720 | fixture information |
| 32 | Wycombe YMCA v Newland Bible Class | 18950720 | fixture information |
| 33 | Bayners XI v Permanent Staff Of The Second Batt Oxford Light Infantry | 18950805 | match information |
| 33 | High Wycombe v Mr E Stevens XI | 18950803 | match information |
| 33 | Saturday fixtures | 18950803 | fixture information |
| 34 | Gerrards Cross v Osborne Stevens & Co | 18950731 | match information |
| 34 | Wycombe Marsh match list | 18950000 | team information |
| 34 | Wycombe YMCA fixture information | 18950800 | fixture information |
| 35 | Parish Church v Moulsoe | 18950805 | match information |
| 35 | Parish Church v Penny Stratford St Martin | 18950803 | match information |
| 37 | Bucks Rural League | 18950800 | league information |
| 37 | Fine Apple v King's Head | 18950805 | match information |
| 37 | Stokechurch v Shiremill | 18950806 | match information |
| 38 | Marlow v Mr J Monro Walker's XI | 18950824 | match information |
| 39 | Mr W Pearce's XI v Southall | 18950824 | match information |
| 40 | Mr Hoare's Sutton XI v Haddenham | 18950727 | match information |
| 41 | Cambridge County v Hunts | 18950731 | match information |
| 41 | Cambridge County v MCC And Ground | 18950731 | match information |
| 41 | Cambridgeshire Cricket Cup final fixture | 18950800 | fixture information |
| 41 | Histon And Impington v Old Higher Grade | 18950000 | match information |
| 41 | Old Higher Grade v Sawston | 18950727 | match information |
| 43 | First-class batsmen averages | 18950800 | statistics |
| 43 | Kumar Shri Ranjitsinhji | 18950000 | biography |
| 46 | Langley v Lane End Highfield | 18950615 | match information |
| 49 | Hollington v Heaton Mersey | 18950727 | match information |
| 49 | North East Cheshire League | 18950800 | league information |
| 49 | Stockport and District Shield Competition | 18950800 | award information |
| 50 | Bollington v Heaton Mersey | 18950727 | match information |
| 50 | Castleton v Stockport | 18950727 | match information |
| 50 | Lancashire Hill SS v Haughton Wesleyans First XI | 18950727 | match information |
| 50 | Macclesfield v Poynton | 18950727 | match information |
| 50 | Mr G H Ling's XI v Cheshire | 18950727 | match information |
| 50 | North East Cheshire League | 18950800 | league information |
| 50 | Phoenix v Manchester South End | 18950727 | match information |
| 50 | Reddish Vale v Denton Wesleyans | 18950727 | match information |
| 50 | St Matthew's v Hanover Second XI | 18950727 | match information |
| 50 | St Thomas' Athletic v Norbury Second XI | 18950727 | match information |
| 50 | Stockport Congregational v Raddish St Elisabeth's | 18950727 | match information |
| 50 | Stockport Great Moor v Sirines | 18950727 | match information |
| 50 | Stockport and District Shield Competition | 18950800 | league information |
| 50 | Urmston v Bramall | 18950727 | match information |
| 51 | Hanover First XI v Heywood's Excelsior First XI | 18950800 | match information |
| 51 | Macclesfield v Lever-Daulby | 18950809 | match information |
| 51 | St Joseph's Handen v St Thomas' Hyde | 18950810 | match information |
| 52 | Bollington Second XI v Bosworth | 18950816 | match information |
| 52 | Bollington v Sandbach | 18950816 | match information |
| 52 | Bramall First XI v Stockport Second XI | 18950816 | match information |
| 52 | Chadle Hulme v Sale Second XI | 18950816 | match information |
| 52 | Hanover Second XI v Heywood's Excelsior Second XI | 18950816 | match information |
| 52 | Hazel Grove v Hazel Grove Tradesmen | 18950816 | match information |
| 52 | Kersal v Heaton Mersey | 18950816 | match information |
| 52 | Lancashire Hill Second XI v Stockport Lads Club First XI | 18950816 | match information |
| 52 | Macclesfield v Lavenshulme | 18950816 | match information |
| 52 | Phoenix v Martinrigg | 18950816 | match information |
| 52 | St Joseph's Reddish v St Thomas' Hyde | 18950810 | match information |
| 52 | Stockport v Great Moor | 18950816 | match information |
| 52 | Stockport v Little Lever | 18950814 | match information |
| 53 | Harpurhey B S v Haslingden Wesleyans Second XI | 18950800 | match information |
| 53 | Manchester v Cheshire Rolling | 18950800 | match information |
| 54 | Bromhro Pool v Police First XI | 18950817 | match information |
| 54 | Ormskirk v Park | 18950817 | match information |
| 54 | Park v Victoria | 18950821 | match information |
| 54 | Victoria v New Brighton | 18950817 | match information |
| 54 | Wirral | 18950817 | newspaper cuttings |
| 54 | Woodland season summary | 18950000 | team information |
| 55 | All Saints open dates | 18950800 | fixture information |
| 55 | All Saints v Comet | 18950824 | match information |
| 55 | Bebington Bible Class v St John's Second XI | 18950817 | match information |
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
| 56 | Hollinwood v Fairfield | 18950824 | match information |
| 56 | St Thomas' Athletic match list | 18950800 | team information |
| 57 | Bollington v Fairfield | 18950824 | match information |
| 57 | Cheetham Second XI v Levenshulme Second XI | 18950824 | match information |
| 57 | Chorlton v Macclesfield Conservatives | 18950824 | match information |
| 57 | Didsbury Second XI v Poynton Second XI | 18950824 | match information |
| 57 | Didsbury v Poynton | 18950824 | match information |
| 57 | Lads' Club Second XI v St Thomas' Athletic | 18950824 | match information |
| 57 | Phoenix v Conservatives | 18950824 | match information |
| 57 | Reddish Vale v Mr R P Hammond's Team | 18950824 | match information |
| 57 | Sixworks Men's v Stockport Post Office | 18950821 | match information |
| 57 | St Joseph's team information | 18950800 | team information |
| 57 | St Thomas' Athletic fixture information | 18950831 | fixture information |
| 57 | Stockport Congregationals Second XI v Longsight Second XI | 18950824 | match information |
| 57 | Stockport Second XI v Cheadle Hulme Second XI | 18950824 | match information |
| 57 | Stockport v Cheadle Hulme | 18950824 | match information |
| 58 | Birkenhead Victoria team information | 18950000 | team information |
| 58 | Formby team information | 18950000 | team information |
| 58 | Liverpool team information | 18950000 | team information |
| 58 | Northern team information | 18950000 | team information |
| 58 | Presco team information | 18950000 | team information |
| 59 | Birkenhead Park team aggregates | 18950900 | statistics |
| 59 | Birkenhead Victoria First XI team aggregates | 18950900 | statistics |
| 59 | Birkenhead fixture information | 18950914 | fixture information |
| 59 | Oxton team aggregates | 18950900 | statistics |
| 59 | Rock Ferry Second XI player statistics | 18950900 | statistics |
| 59 | Rock Ferry Second XI team aggregates | 18950900 | statistics |
| 59 | Rock Ferry team aggregates | 18950900 | statistics |
| 59 | St Aidan's team information | 18950900 | team information |
| 60 | Birkenhead Park team aggregates | 18950900 | statistics |
| 60 | Birkenhead Victoria team aggregates | 18950900 | statistics |
| 60 | Oxton Second XI team aggregates | 18950900 | statistics |
| 60 | Oxton match list | 18950900 | team information |
| 60 | Rock Ferry Second XI team aggregates | 18950900 | statistics |
| 60 | Rock Ferry team aggregates | 18950900 | statistics |
