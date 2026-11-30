"""Releve des bulletins mensuels de temperatures, puis nettoyage et chargement SQL.

Chaque bloc est un mois. Les valeurs NP (non parvenu) restent en texte ici :
elles deviennent vides au nettoyage. Les noms de stations sont ceux du bulletin.
"""

import pandas as pd

from cleaning.clean_temperatures import nettoyer_temperatures
from config import DOSSIER_BRUT, DOSSIER_NETTOYE, assurer_dossiers
from database.db import compter, remplacer_temperatures

# annee, mois, lignes « station;tmax_max;tmax_min;tmin_max;tmin_min »
BULLETINS = {
    (2020, 1): """
Bakel;40.0;30.6;24.0;13.8
Bambey;39.5;29;24.0;14.8
Cap;38.5;27.9;22.7;16.2
Dakar;38.0;22.5;22.0;16.8
Diourbel;41.0;29.9;24.0;12.5
Fatick;40.0;29.7;23.5;13.5
Goudiry;40.5;31.4;23.1;12.3
Kaolack;40.0;30.5;25.4;14.7
Kedougou;39.8;32.2;NP;NP
Kolda;40.7;30.4;20.8;10.5
Koungheul;44.1;28.9;25.1;11.9
Linguere;40.0;29.0;26.0;12.5
Matam;40.0;28.2;24.0;12.3
Mbour;39.7;30.0;21.5;13.5
Nioro;40.8;30.8;20.1;12.0
Podor;41.5;27.5;24.2;11.5
Ranerou;38.6;28.0;26.0;14.0
Saint Louis;40.0;27.5;22.2;11.5
Tambacounda;40.0;31.3;25.5;14.7
Thies;40.4;28.6;22.4;13.6
Velingara;40.4;29.5;21.6;12.0
Ziguinchor;41.0;31.5;22.5;12.5
""",
    (2020, 2): """
Bakel;42.2;36;29.4;17.5
Bambey;40;35;29.8;16
Cap;39.7;28.6;22.6;16.2
Dakar;39;18.5;23.8;17.5
Diourbel;41.5;36.3;30.7;17.8
Fatick;42.4;35.2;27.5;17.5
Goudiry;42.7;37;27.5;14
Kaolack;42.2;34.8;27.5;19.1
Kedougou;42;37;NP;NP
Kolda;43;38.3;23.6;12.3
Koungheul;43.6;10;27.2;15.5
Linguere;40.8;34.5;28;16.5
Louga;NP;NP;NP;NP
Matam;41;34;30;18.8
Mbour;42.1;35.4;28;10
Nioro;40.5;28.5;25.6;14
Podor;42.5;36.2;26.7;14.7
Ranerou;41.2;34;26.5;15.3
Saint Louis;40.5;36;29;16.5
Simenti;39.6;27.3;27.9;15.1
Tamba;NP;NP;NP;NP
Thies;42.4;37.9;28.6;17.8
Velingara;39.6;30.5;25.1;17.5
Ziguinchor;43;38;24.6;13
""",
    (2020, 3): """
Bakel;44.7;35;28;19
Bambey;42.5;30.4;24.6;16.6
Cap;41.6;29;23;18.5
Dakar;37.9;22.9;21.9;17.4
Diourbel;44.3;33.5;24;17
Fatick;43.5;33;25.3;17.5
Goudiry;44.6;36;24.8;18.4
Kaolack;44;34.7;24.7;18.6
Kedougou;43;38.3;NP;NP
Kolda;44.6;36.9;23.6;17
Koungheul;45.5;36;26.1;15
Linguere;43;33;26;17
Louga;NP;NP;NP;NP
Matam;43.7;31;25.4;16
Mbour;43.8;35;24.2;16.1
Nioro;45.2;28;22.7;14
Podor;44.4;35;24.1;16
Ranerou;43.2;31;27.5;15.5
Stlouis;43;32;26;18.6
Tamba;NP;NP;NP;NP
Thies;43.4;35.5;25.9;19.4
Velingara;43.9;25.5;25;18.9
Ziguinchor;44.5;36;24;15
""",
    (2020, 4): """
Bakel;46.2;39;32;25.2
Bombey;44.5;29.5;25;19.6
Cap;39.8;26.9;23;18.6
Dakar;39.5;24;21;18
Diourbel;45.5;33.2;26.7;19
Fatick;44.7;31.7;26.8;19.4
Goudiry;46;39.6;31;24.3
Kaolack;45.2;31.5;27.2;20.2
Kedougou;45;37;NP;NP
Kolda;44.9;37;28.2;22.2
Koungheul;46.8;38.3;27.7;20.3
Linguere;46.6;33;28;18.6
Louga;44.5;28.4;24.9;17.5
Matam;46.7;37.2;33.4;23.2
Mbour;45.3;26;25.2;16
Nioro;45.7;27.6;25.6;16.5
Podor;46.5;33.5;30.5;18.5
Ranerou;47;35;31;21
Stlouis;44.7;25.6;22;17
Tamba;45.2;32.6;31.5;25
Thies;41.5;26.6;23.1;18.4
Velingara;44.2;37;29.2;20.5
Ziguinchor;44;35;23.5;19.5
""",
    (2020, 5): """
Bakel;47.5;39.8;33.5;23.7
Bambey;44.5;35.2;25;20.4
Cap;31.5;27.3;25.6;21
Dakar;29.9;25;24;18.8
Diourbel;46.3;38.3;25.4;20.3
Fatick;43.8;35.2;24;20.2
Goudiry;46.5;35.3;30.5;25
Kaolack;45.5;36.5;25;21
Kedougou;44.3;33;NP;NP
Kolda;45.5;39;27.5;22.6
Koungheul;46;37.5;26.9;22.1
Linguere;46;39;28;20.5
Louga;45.1;33.3;28;19.2
Matam;48.4;41;33;26.6
Mbour;45.5;26;24;15.5
Nioro;44.2;27;24.2;17
Podor;47;41.6;31;19.6
Ranerou;47;39;32;24
Saint Louis;45;26.7;24;18
Tambacounda;44.7;38.1;30;22.2
Thies;44;29;23.1;19.1
Velingara;44;35.5;28.2;21.5
Ziguinchor;42.5;32.5;28.2;19.7
""",
    (2020, 11): """
Bakel;41.2;33.2;26.1;13.7
Bambey;40.4;32.5;26.2;15.6
Cap;36.7;30.5;28.4;19.1
Dakar;39.2;27.8;27.5;19.6
Diass;40.1;29.9;25.5;18.8
Diourbel;41.1;34;26.4;16.4
Fatick;40.5;32.2;26.5;17.5
Goudiry;NP;NP;20.5;7.8
Kaolack;40;34;25.5;17
Kedougou;39.7;35.5;NP;NP
Kolda;37.8;32.5;24.3;13
Koungheul;40.4;36.1;26;13.7
Linguere;42.7;32.5;25;14.5
Louga;42;31.5;24.5;18.4
Matam;46;33.3;26.5;15.5
Mbour;40.5;31;22;12.4
Nioro;42;35;25.2;12
Podor;40.5;30.9;25.8;16.9
Ranerou;41.5;32;25;12.9
Saint Louis;40.3;28.4;26;16
Tambacounda;41.5;36;24.5;15.6
Thies;40.5;29;26;18
Velingara;38.8;32.4;26;13
Ziguinchor;37.5;33;25.5;16
""",
    (2020, 12): """
Bakel;41.5;31.5;21.5;14.3
Bambey;38;32.1;21.6;13.5
Cap;35;23.7;22.4;18.4
Dakar;29.6;25;24.5;18.8
Diass;35.7;30.2;21.3;16.6
Diourbel;39.4;33.4;21.5;15.4
Fatick;38.4;32.5;21.5;14.6
Goudiry;NP;NP;17;10.5
Kaolack;39.1;33;23;16.5
Kedougou;40;34.3;NP;NP
Kolda;38.6;32.8;21.7;13.9
Koungheul;43.5;33.7;22;14.1
Linguere;39;33;22.5;12
Louga;37.5;32.5;22;15
Matam;41.5;32.2;22.8;13.7
Mbour;38.7;32;18.6;13
Nioro;41.1;34.5;18.2;11.5
Podor;36.8;31.4;24;13
Ranerou;38.5;31.4;25.5;13
Saint Louis;34;21.7;21;13
Tambacounda;40.5;33;22.8;16.1
Thies;36;31;20.7;15.2
Velingara;38.5;32.6;23.5;15.5
Ziguinchor;38.2;31.8;21;15
""",
    (2021, 1): """
Bakel;40.6;32.9;21.7;14
Bambey;39.6;29;21.6;10.8
Cap;36.2;29.5;21.4;16
Dakar;33.4;22;21.3;16.1
Diass;37.9;25.6;21.4;14.6
Diourbel;41.3;30.5;21.2;14.5
Fatick;38.8;29;38.5;14
Goudiry;NP;NP;19.8;9
Kaolack;40.5;32.5;21.6;16.5
Kedougou;40.3;30.3;NP;NP
Kolda;39.5;33.6;19.7;11.8
Koungheul;42.3;34.1;21.6;11.6
Linguere;40;29;22;14
Louga;39.9;27.5;21.5;15.5
Matam;41.2;30.4;19.7;13.2
Mbour;38.5;29.5;17.7;13.5
Nioro;42.2;32.7;19.6;10.5
Podor;39.5;26.7;20.4;13
Ranerou;39;29.5;22.5;14.1
Saint Louis;37.5;25;21;14
Tambacounda;41;34;22.5;14.5
Thies;38.5;27;21;15.9
Velingara;39;32;22.1;14.5
Ziguinchor;39;31.1;19.6;13
""",
    (2021, 2): """
Bakel;41.2;32.9;26;17
Bambey;40;29;23.1;14
Cap;37;29.5;22;16.1
Dakar;33.5;22;20.4;17
Diass;38.2;22.1;21.1;14.7
Diourbel;40;25.4;29.7;15.4
Fatick;40.1;26.9;25.5;16.4
Goudiry;NP;NP;27.5;15.4
Kaolack;41.8;30;25.8;17
Kedougou;42;33.8;NP;NP
Kolda;41.2;31.2;26;14.3
Koungheul;43;28.5;27.1;15
Linguere;41;27;25;14
Louga;40.1;26;23.5;13.5
Matam;41.5;30.6;26;15.3
Mbour;40.4;25;22.8;14
Nioro;41.7;31.4;22.6;12
Podor;39.5;27;23.5;13
Ranerou;40;27.9;27.3;14
Saint Louis;38.5;24.3;22.4;13.8
Tambacounda;42.1;21.7;26.6;19
Thies;40.5;24.5;23.5;15
Velingara;40.3;33;27;17
Ziguinchor;40.5;28;24;16
""",
    (2021, 4): """
Bakel;46.7;43.1;32;23.2
Bambey;43.9;34;22.6;17.9
Cap;35.3;26;22.3;18.5
Dakar;27.5;23.7;20.2;17
Diourbel;44.5;37.1;24.5;19.5
Fatick;45;37.5;22.6;19.5
Goudiry;NP;NP;28.7;24
Kaolack;45.8;36.7;25.6;20.5
Kedougou;44;40;NP;NP
Kolda;45;40.5;25;21.2
Koungheul;46.7;41.4;24.4;20.5
Linguere;46.4;39.5;28;20
Louga;45;32;25;16.8
Matam;47;43;29.1;23
Mbour;44;24;23;15.2
Nioro;46.8;39.7;22;19.5
Podor;45.3;38;26.9;18.7
Ranerou;45.5;40.2;30.7;23.5
Saint Louis;41.9;26;20.2;15
Tambacounda;44.7;38.1;30;22.2
Thies;44;29;23.1;19.1
Velingara;44;35.5;28.2;21.5
Ziguinchor;42.5;32.5;28.2;19.7
""",
    (2021, 5): """
Bakel;47.2;41.2;33;18.8
Bambey;44.6;32.7;24;17.4
Cap;36.1;26.6;24.6;19.8
Dakar;27.8;23.6;22.6;16.8
Diass;38.5;26.7;23.7;17.1
Diourbel;45.7;36.1;25.5;19
Fatick;45.6;35.4;25;19.2
Goudiry;NP;NP;31;19.8
Kaolack;46.4;34.6;26.3;20.5
Kedougou;44.2;29.8;30;23.8
Kolda;43.8;37.5;27;18.5
Koungheul;47.5;38.9;27;19.1
Linguere;45.9;37.5;29;18
Louga;45;30;25.4;18
Matam;48;40.4;32.3;18
Mbour;46;26;22.5;17
Nioro;47.5;34.6;24.1;15.5
Podor;46.3;27;30.5;18
Ranerou;47.2;38;32;17
Saint Louis;39.5;25.2;22.1;16
Tambacounda;45.5;39.4;29.8;21.9
Thies;41.5;28.6;22;17.6
Velingara;43.5;39;29.5;21
Ziguinchor;40.6;34.8;24.5;19.6
""",
}


def relever_bulletins():
    lignes = []
    for (annee, mois), bloc in BULLETINS.items():
        for ligne in bloc.strip().splitlines():
            station, tmax_max, tmax_min, tmin_max, tmin_min = ligne.split(";")
            lignes.append(
                {
                    "annee": annee,
                    "mois": mois,
                    "station": station,
                    "tmax_max": tmax_max,
                    "tmax_min": tmax_min,
                    "tmin_max": tmin_max,
                    "tmin_min": tmin_min,
                }
            )
    return lignes


def main():
    assurer_dossiers()
    brut = relever_bulletins()
    pd.DataFrame(brut).to_csv(DOSSIER_BRUT / "temperatures_brutes.csv", index=False, encoding="utf-8-sig")
    propre = nettoyer_temperatures(brut)
    propre.to_csv(DOSSIER_NETTOYE / "temperatures.csv", index=False, encoding="utf-8-sig")
    remplacer_temperatures(propre)
    print(f"{len(propre)} releves, {propre['station'].nunique()} stations")
    print(compter())


if __name__ == "__main__":
    main()
