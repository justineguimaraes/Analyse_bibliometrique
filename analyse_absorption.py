import pandas as pd

# Charger membres
membres = pd.read_csv('data/membres.csv')
print('=== COMPOSITION DES EQUIPES ===')
print(membres.groupby('equipe').size())

# Charger publications
pubs = pd.read_csv('data/cache/pubs_final.csv')

# Créer mapping author_id -> equipe
membre_equipes = {i: row['equipe'] for i, row in membres.iterrows()}
pubs['equipe'] = pubs['author_id'].map(membre_equipes)

print('\n=== PUBLICATIONS PAR EQUIPE (total) ===')
pub_par_equipe = pubs.groupby('equipe').size()
print(pub_par_equipe)

print('\n=== PRODUCTIVITE PAR MEMBRE ===')
taille_equipes = membres.groupby('equipe').size()
for eq in ['IDD', 'SETR']:
    total = pub_par_equipe.get(eq, 0)
    effectif = taille_equipes.get(eq, 1)
    print(f'{eq}: {total/effectif:.1f} pubs/membre')

print('\n=== PUBLICATIONS PAR MEMBRE (détail) ===')
for i, row in membres.iterrows():
    nb = len(pubs[pubs['author_id'] == i])
    statut = "actif" if nb >= 3 else ("peu actif" if nb >= 1 else "inactif")
    print(f"{row['equipe']:4s} - {row['nom']:18s} ({row['prenom']:10s}): {nb:2d} pubs - {statut}")

print('\n=== QUALITE PAR EQUIPE (CORE A*/A) ===')
for eq in ['IDD', 'SETR']:
    eq_pubs = pubs[pubs['equipe'] == eq]
    top = eq_pubs[eq_pubs['rank'].isin(['A*', 'A'])]
    print(f'{eq}: {len(top)} pubs A*/A sur {len(eq_pubs)} ({100*len(top)/len(eq_pubs) if len(eq_pubs)>0 else 0:.1f}%)')

print('\n=== SCIMAGO Q1 PAR EQUIPE ===')
for eq in ['IDD', 'SETR']:
    eq_pubs = pubs[pubs['equipe'] == eq]
    q1 = eq_pubs[eq_pubs['quartile'] == 'Q1']
    print(f'{eq}: {len(q1)} pubs Q1 sur {len(eq_pubs)} ({100*len(q1)/len(eq_pubs) if len(eq_pubs)>0 else 0:.1f}%)')

print('\n=== MEMBRES ACTIFS/PEU ACTIFS/INACTIFS ===')
for eq in ['IDD', 'SETR']:
    actifs = peu_actifs = inactifs = 0
    for i, row in membres[membres['equipe'] == eq].iterrows():
        nb = len(pubs[pubs['author_id'] == i])
        if nb >= 3: actifs += 1
        elif nb >= 1: peu_actifs += 1
        else: inactifs += 1
    total = actifs + peu_actifs + inactifs
    pct_actifs = 100 * actifs / total if total > 0 else 0
    print(f'{eq}: {actifs} actifs ({pct_actifs:.0f}%), {peu_actifs} peu actifs, {inactifs} inactifs')

print('\n=== TOP 3 PRODUCTEURS PAR EQUIPE ===')
for eq in ['IDD', 'SETR']:
    eq_membres_idx = membres[membres['equipe'] == eq].index.tolist()
    prod = []
    for i in eq_membres_idx:
        nb = len(pubs[pubs['author_id'] == i])
        nom = membres.loc[i, 'nom']
        prod.append((nom, nb))
    prod.sort(key=lambda x: x[1], reverse=True)
    total_equipe = sum(p[1] for p in prod)
    print(f'{eq} (total: {total_equipe} pubs):')
    for nom, nb in prod[:3]:
        pct = 100 * nb / total_equipe if total_equipe > 0 else 0
        print(f'  - {nom}: {nb} pubs ({pct:.1f}%)')
