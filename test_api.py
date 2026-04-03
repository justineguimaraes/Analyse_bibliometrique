import requests
import time

API_URL = "http://localhost:8000"

def wait_for_api():
    print("⏳ Attente du démarrage de l'API...")
    for _ in range(30):
        try:
            r = requests.get(f"{API_URL}/docs")
            if r.status_code == 200:
                print("✅ API prête !")
                return True
        except:
            pass
        time.sleep(1)
    print("❌ API indisponible.")
    return False

def test_endpoint(name, url, method="GET", json_data=None):
    print(f"🔹 Test: {name} ({method} {url})")
    full_url = f"{API_URL}{url}"
    try:
        if method == "GET":
            response = requests.get(full_url)
        else:
            response = requests.post(full_url, json=json_data)
            
        if response.status_code == 200:
            print(f"  ✅ OK (200) - Longueur réponse: {len(str(response.json()))} chars")
            return response.json()
        else:
            print(f"  ❌ ERREUR {response.status_code}: {response.text}")
            return None
    except Exception as e:
        print(f"  ❌ EXCEPTION: {e}")
        return None

if __name__ == "__main__":
    if wait_for_api():
        # 1. Test Liste des membres
        membres = test_endpoint("Liste des membres", "/api/membres")
        
        # 2. Test Détail d'un membre (prendre le premier)
        if membres and len(membres) > 0:
            pid = membres[0]['id']
            test_endpoint(f"Détail du membre {pid}", f"/api/membres/{pid}")
            
        # 3. Test Filtrage Membres par équipe
        test_endpoint("Membres équipe IDD", "/api/membres?equipe=IDD")
        
        # 4. Test Indicateurs d'équipe
        test_endpoint("Indicateurs équipe IDD", "/api/equipes/IDD/indicateurs")
        
        # 5. Test Collaboration Graph
        test_endpoint("Graphe de collaboration global", "/api/collaboration/graphe")
        test_endpoint("Graphe de collaboration IDD", "/api/collaboration/graphe?equipe=IDD")
        
        # 6. Test Simulation Marginalisation
        if membres and len(membres) > 0:
            pid = membres[0]['id']
            test_endpoint("Simulation Marginalisation (-100%)", "/api/simulation/marginalisation", method="POST", json_data={
                "member_ids": [pid],
                "taux_reduction": 1.0
            })
            
        # 7. Test Simulation Transfert
        if membres and len(membres) > 0:
            pid = membres[0]['id']
            test_endpoint("Simulation Transfert (IDD -> SETR)", "/api/simulation/transfert", method="POST", json_data={
                "member_id": pid,
                "equipe_origine": "IDD",
                "equipe_destination": "SETR"
            })
            
        print("\n🎉 Tous les tests sont terminés.")
