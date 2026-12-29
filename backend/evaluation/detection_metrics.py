"""SENTINEL — Detection Evaluation Metrics"""
import numpy as np

def compute_iou(box1, box2):
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[0]+box1[2], box2[0]+box2[2])
    y2 = min(box1[1]+box1[3], box2[1]+box2[3])
    inter = max(0, x2-x1) * max(0, y2-y1)
    union = box1[2]*box1[3] + box2[2]*box2[3] - inter
    return inter / (union + 1e-10)

def compute_map(predictions: list, ground_truths: list, iou_threshold: float = 0.5) -> dict:
    """Compute mAP at given IoU threshold."""
    if not predictions or not ground_truths:
        return {"mAP": 0.0, "per_class": {}}
    classes = set(p["class_name"] for p in predictions)
    ap_per_class = {}
    for cls in classes:
        cls_preds = sorted([p for p in predictions if p["class_name"] == cls],
                          key=lambda x: x["confidence"], reverse=True)
        cls_gts = [g for g in ground_truths if g["class_name"] == cls]
        if not cls_gts:
            ap_per_class[cls] = 0.0
            continue
        tp = np.zeros(len(cls_preds))
        fp = np.zeros(len(cls_preds))
        matched = set()
        for i, pred in enumerate(cls_preds):
            best_iou = 0
            best_gt = -1
            for j, gt in enumerate(cls_gts):
                iou = compute_iou(
                    [pred["bbox"]["x"], pred["bbox"]["y"], pred["bbox"]["w"], pred["bbox"]["h"]],
                    [gt["bbox"]["x"], gt["bbox"]["y"], gt["bbox"]["w"], gt["bbox"]["h"]]
                )
                if iou > best_iou:
                    best_iou = iou
                    best_gt = j
            if best_iou >= iou_threshold and best_gt not in matched:
                tp[i] = 1
                matched.add(best_gt)
            else:
                fp[i] = 1
        tp_cum = np.cumsum(tp)
        fp_cum = np.cumsum(fp)
        precision = tp_cum / (tp_cum + fp_cum + 1e-10)
        recall = tp_cum / (len(cls_gts) + 1e-10)
        ap = float(np.trapz(precision, recall))
        ap_per_class[cls] = round(ap, 4)
    mAP = float(np.mean(list(ap_per_class.values())))
    return {"mAP": round(mAP, 4), "per_class": ap_per_class}
