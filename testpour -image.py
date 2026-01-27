from ultralytics import YOLO
import cv2
import pickle
import numpy as np
import matplotlib.pyplot as plt

# Configuration
IMAGE_PATH = "cap.png"
PICKLE_FILE = "parking.pkl"

# Charger l'image et les slots
image = cv2.imread(IMAGE_PATH)
with open(PICKLE_FILE, "rb") as f:
    parking_slots = pickle.load(f)

print(f"🔄 Démarrage avec {len(parking_slots)} places")

# Charger YOLO
model = YOLO("yolo11s.pt")
results = model(image)
result = results[0]

annotated_img = image.copy()

# Détection YOLO des véhicules
car_boxes = []
vehicle_confidences = []

for i, cls in enumerate(result.boxes.cls):
    cls_id = int(cls)
    cls_name = result.names[cls_id]
    confidence = result.boxes.conf[i].cpu().numpy()
    
    if cls_name.lower() in ["car", "truck", "bus", "motorcycle"] and confidence > 0.5:
        box = result.boxes.xyxy[i].cpu().numpy().astype(int)
        car_boxes.append(box)
        vehicle_confidences.append(confidence)
        
        # Dessiner les boîtes YOLO en bleu
        cv2.rectangle(annotated_img, (box[0], box[1]), (box[2], box[3]), (255, 200, 0), 2)
        cv2.putText(annotated_img, f"{cls_name}:{confidence:.2f}", 
                   (box[0], box[1]-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 0), 1)

print(f"🚗 Véhicules détectés par YOLO: {len(car_boxes)}")

# Fonction pour vérifier si une voiture est dans une place
def is_car_in_slot(slot_coords, car_boxes, min_overlap_ratio=0.3):
    """Vérifie si une voiture YOLO est suffisamment dans la place"""
    pts = np.array(slot_coords, np.int32)
    
    # Créer masque de la place
    slot_mask = np.zeros(image.shape[:2], dtype=np.uint8)
    cv2.fillPoly(slot_mask, [pts], 255)
    slot_area = cv2.countNonZero(slot_mask)
    
    if slot_area == 0:
        return False, 0
    
    for box in car_boxes:
        x1, y1, x2, y2 = box
        
        # Créer masque de la voiture
        car_mask = np.zeros(image.shape[:2], dtype=np.uint8)
        cv2.rectangle(car_mask, (x1, y1), (x2, y2), 255, -1)
        
        # Calculer l'intersection
        intersection = cv2.bitwise_and(slot_mask, car_mask)
        intersection_area = cv2.countNonZero(intersection)
        
        # Ratio d'overlap : intersection / surface_place
        overlap_ratio = intersection_area / slot_area
        
        # Si la voiture couvre assez la place
        if overlap_ratio > min_overlap_ratio:
            return True, overlap_ratio
    
    return False, 0

# Fonction de binarisation simplifiée
def calculate_occupancy_rate(image, slot_coords):
    """Calcule le taux d'occupation d'une place"""
    mask = np.zeros(image.shape[:2], dtype=np.uint8)
    pts = np.array(slot_coords, np.int32)
    cv2.fillPoly(mask, [pts], 255)
    
    roi = cv2.bitwise_and(image, image, mask=mask)
    
    if cv2.countNonZero(mask) == 0:
        return 0
    
    # Conversion et binarisation
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    
    # Seuil adaptatif pour différentes conditions lumineuses
    binary = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                  cv2.THRESH_BINARY_INV, 11, 2)
    
    # Calcul du taux
    total_pixels = cv2.countNonZero(mask)
    occupied_pixels = cv2.countNonZero(binary)
    occupancy_rate = (occupied_pixels / total_pixels) * 100
    
    return occupancy_rate

# STRATÉGIE DE DÉTECTION
occupancy_count = 0
slot_analysis = []

for idx, slot in enumerate(parking_slots):
    pts = np.array(slot, np.int32).reshape((-1, 1, 2))
    
    # ÉTAPE 1: YOLO - Y a-t-il une voiture dans cette place?
    has_car, overlap_ratio = is_car_in_slot(pts, car_boxes, min_overlap_ratio=0.4)
    
    # ÉTAPE 2: Calcul du taux d'occupation
    occupancy_rate = calculate_occupancy_rate(image, pts)
    
    # ÉTAPE 3: Décision
    if has_car and occupancy_rate > 25:  # Seuil de confirmation
        is_occupied = True
        reason = f"Voiture confirmée"
    else:
        is_occupied = False
        reason = f"Libre"
    
    # Mise à jour du compteur
    if is_occupied:
        occupancy_count += 1
        color = (0, 0, 255)  # ROUGE
        status_text = "OCC"
        thickness = 3
    else:
        color = (0, 255, 0)  # VERT
        status_text = "LIB"
        thickness = 2
    
    # Dessiner la place
    cv2.polylines(annotated_img, [pts], isClosed=True, color=color, thickness=thickness)
    
    # 🔥 AJOUT: ID DE LA PLACE et TAUX D'OCCUPATION
    center_x = int(np.mean([p[0][0] for p in pts]))
    center_y = int(np.mean([p[0][1] for p in pts]))
    
    # Texte avec ID de place et taux
    info_text = f"{idx}({occupancy_rate:.0f}%)"
    
    # Arrière-plan semi-transparent pour meilleure lisibilité
    text_size = cv2.getTextSize(info_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
    text_x = center_x - text_size[0] // 2
    text_y = center_y + text_size[1] // 2
    
    # Rectangle d'arrière-plan
    cv2.rectangle(annotated_img, 
                 (text_x - 5, text_y - text_size[1] - 5),
                 (text_x + text_size[0] + 5, text_y + 5),
                 (0, 0, 0), -1)
    cv2.rectangle(annotated_img, 
                 (text_x - 5, text_y - text_size[1] - 5),
                 (text_x + text_size[0] + 5, text_y + 5),
                 color, 1)
    
    # Texte principal (ID + taux)
    cv2.putText(annotated_img, info_text, (text_x, text_y), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)  # Texte blanc
    
    # Statut (OCC/LIB) en dessous
    status_y = center_y + 20
    cv2.putText(annotated_img, status_text, (center_x-12, status_y), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
    
    # Stocker l'analyse
    slot_analysis.append({
        'id': idx,
        'has_car': has_car,
        'overlap_ratio': overlap_ratio,
        'occupancy_rate': occupancy_rate,
        'is_occupied': is_occupied,
        'reason': reason
    })

# RÉSULTATS FINAUX
total_slots = len(parking_slots)
occupancy_percentage = (occupancy_count / total_slots) * 100

# Ajouter le titre principal
cv2.putText(annotated_img, 
           f"Parking: {occupancy_count}/{total_slots} occupés ({occupancy_percentage:.1f}%)", 
           (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)

# Légende
legend_text = "Format: ID(Taux%)  |  OCC=Occupé, LIB=Libre"
cv2.putText(annotated_img, legend_text, 
           (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

# AFFICHAGE
plt.figure(figsize=(16, 10))
plt.imshow(cv2.cvtColor(annotated_img, cv2.COLOR_BGR2RGB))
plt.axis('off')
plt.title("🎯 Détection Parking - ID et Taux d'occupation affichés", fontsize=14, pad=20)
plt.show()

# RAPPORT DÉTAILLÉ
print(f"\n" + "="*70)
print("🎯 RAPPORT COMPLET - TOUTES LES PLACES")
print("="*70)
print(f"🚗 Véhicules YOLO détectés: {len(car_boxes)}")
print(f"🔴 Places occupées: {occupancy_count}")
print(f"🟢 Places libres: {total_slots - occupancy_count}")
print(f"📊 Taux d'occupation global: {occupancy_percentage:.1f}%")

print(f"\n📋 DÉTAIL PAR PLACE:")
print("Format: Place ID | Statut | Taux | Détection YOLO | Overlap")
print("-" * 70)

for analysis in slot_analysis:
    status = "🔴 OCCUPÉE" if analysis['is_occupied'] else "🟢 LIBRE"
    yolo_status = "🚗 OUI" if analysis['has_car'] else "⬜ NON"
    
    print(f"Place {analysis['id']:2d} | {status} | {analysis['occupancy_rate']:5.1f}% | {yolo_status} | {analysis['overlap_ratio']:5.1%}")

# STATISTIQUES
print(f"\n" + "="*70)
print("📈 STATISTIQUES DÉTAILLÉES")
print("="*70)

# Places occupées
occupied_slots = [a for a in slot_analysis if a['is_occupied']]
if occupied_slots:
    avg_occupied_rate = np.mean([a['occupancy_rate'] for a in occupied_slots])
    min_occupied_rate = np.min([a['occupancy_rate'] for a in occupied_slots])
    max_occupied_rate = np.max([a['occupancy_rate'] for a in occupied_slots])
    print(f"🔴 Places OCCUPÉES ({len(occupied_slots)}):")
    print(f"   - Taux moyen: {avg_occupied_rate:.1f}%")
    print(f"   - Taux min: {min_occupied_rate:.1f}%")
    print(f"   - Taux max: {max_occupied_rate:.1f}%")

# Places libres
free_slots = [a for a in slot_analysis if not a['is_occupied']]
if free_slots:
    avg_free_rate = np.mean([a['occupancy_rate'] for a in free_slots])
    min_free_rate = np.min([a['occupancy_rate'] for a in free_slots])
    max_free_rate = np.max([a['occupancy_rate'] for a in free_slots])
    print(f"🟢 Places LIBRES ({len(free_slots)}):")
    print(f"   - Taux moyen: {avg_free_rate:.1f}%")
    print(f"   - Taux min: {min_free_rate:.1f}%")
    print(f"   - Taux max: {max_free_rate:.1f}%")

# Détection YOLO
places_with_yolo = [a for a in slot_analysis if a['has_car']]
print(f"🚗 Détection YOLO:")
print(f"   - Places avec voiture détectée: {len(places_with_yolo)}")
print(f"   - Overlap moyen: {np.mean([a['overlap_ratio'] for a in places_with_yolo]):.1%}")

# Vérification finale
print(f"\n✅ AFFICHAGE TERMINÉ:")
print(f"   - ID des places: ✓")
print(f"   - Taux d'occupation: ✓") 
print(f"   - Statut OCC/LIB: ✓")
print(f"   - Légende complète: ✓")