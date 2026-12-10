;;; THAYSO.lsp - chi thay so lieu (text) trong LIFTING_PLAN_HP_HEATER.dwg
;;; Khong ve, khong di chuyen net nao. Chi sua noi dung TEXT / MTEXT / ATTRIBUTE.
;;; Cach dung: APPLOAD -> chon file nay -> go lenh THAYSO.  Sai thi go U (undo) 1 lan.
;;; Phuong an moi: QAY200, CW 64T, boom 17.7m, R = 6m, cap 89T (bang 64t, XCMG)
;;;   Hang 76T + moc 2.56T (hook 180t = 2.555T) + sling & ma ni 0.2T = 78.76T -> 88.5%
;;;   Sling: 2 x 40T x 140% = 112T ; 76.1/112 = 67.95%

(vl-load-com)

;; Thay chuoi con (moi vi tri xuat hien)
(defun thayso:rep (s old new / i r)
  (setq r "")
  (while (setq i (vl-string-search old s))
    (setq r (strcat r (substr s 1 i) new)
          s (substr s (+ i 1 (strlen old)))
    )
  )
  (strcat r s)
)

;; Chuoi dai, duy nhat -> thay chuoi con
(setq thayso:sub
  '(("R7M/78T"                  . "R6M/89T")
    ("Working radius: 7m"       . "Working radius: 6m")
    ("Capacity: 78 Ton"         . "Capacity: 89 Ton")
    ("HP HEATER - 64.88T"       . "HP HEATER - 76T")
    ("11.0m x 2.386 x 2.5634m"  . "11.018m x 2.507 x 2.972m")
    ("SWL 30T/12M"              . "SWL 40T/12M")
    ("30T x 140% x 2nos = 84T"  . "40T x 140% x 2nos = 112T")
    ("Total Lifting weight: 65T". "Total Lifting weight: 76.1T")
    ("65/84 = 77.38%"           . "76.1/112 = 67.95%")
   )
)

;; So ngan trong bang tinh -> chi thay khi ca o text dung bang dung chuoi nay
(setq thayso:exact
  '(("07"    . "06")      ; Max working radius
    ("58"    . "62")      ; Boom angle (R6, cung cach tinh cua ban ve cu) - kiem tra lai voi LMI
    ("78"    . "89")      ; Crane capacity
    ("2.55"  . "2.56")    ; Hook weight
    ("67.58" . "78.76")   ; Total lifting weight
    ("86.6"  . "88.5")    ; Crane utilization rate
   )
)

(defun thayso:count (key alist) (cdr (assoc key alist)))

(defun c:THAYSO (/ doc lays locked hits zero1 obj s new p e y n
                   thayso:do thayso:visit)
  (setq doc  (vla-get-ActiveDocument (vlax-get-acad-object))
        hits '()
        zero1 '()
  )
  (vla-StartUndoMark doc)

  ;; mo khoa tam thoi cac layer bi khoa
  (setq locked '())
  (vlax-for l (vla-get-Layers doc)
    (if (= (vla-get-Lock l) :vlax-true)
      (progn (setq locked (cons l locked)) (vla-put-Lock l :vlax-false))
    )
  )

  ;; xu ly 1 doi tuong co TextString
  (defun thayso:do (obj / s new p y)
    (setq s (vla-get-TextString obj) new s)
    ;; chuoi dai
    (foreach p thayso:sub
      (if (vl-string-search (car p) new)
        (progn
          (setq new (thayso:rep new (car p) (cdr p)))
          (setq hits (cons (car p) hits))
        )
      )
    )
    ;; so ngan: so sanh ca chuoi (bo khoang trang)
    (setq p (assoc (vl-string-trim " " s) thayso:exact))
    (if p
      (progn (setq new (cdr p)) (setq hits (cons (car p) hits)))
    )
    ;; "0.1" xuat hien 2 lan (Equipment Weight & Webbing Sling) -> xu ly sau theo cao do
    (if (= (vl-string-trim " " s) "0.1")
      (progn
        (setq y (cadr (vlax-get obj 'InsertionPoint)))
        (setq zero1 (cons (cons obj y) zero1))
      )
    )
    (if (/= new s) (vla-put-TextString obj new))
  )

  (defun thayso:visit (blk / nm)
    (setq nm (vla-get-Name blk))
    (if (and (= (vla-get-IsXRef blk) :vlax-false)
             (not (wcmatch (strcase nm) "`*D*"))) ; bo qua block cua dimension
      (vlax-for obj blk
        (setq e (vla-get-ObjectName obj))
        (cond
          ((member e '("AcDbText" "AcDbMText"))
           (vl-catch-all-apply 'thayso:do (list obj)))
          ((and (= e "AcDbBlockReference")
                (= (vla-get-HasAttributes obj) :vlax-true))
           (foreach a (vlax-invoke obj 'GetAttributes)
             (vl-catch-all-apply 'thayso:do (list a))))
        )
      )
    )
  )

  (vlax-for blk (vla-get-Blocks doc) (thayso:visit blk))

  ;; 0.1 tren = Equipment Weight -> 76 ; 0.1 duoi = Webbing Sling Weight -> 0.2
  (if (= (length zero1) 2)
    (progn
      (setq zero1 (vl-sort zero1 '(lambda (a b) (> (cdr a) (cdr b)))))
      (vla-put-TextString (car (car zero1))  "76")
      (vla-put-TextString (car (cadr zero1)) "0.2")
      (setq hits (cons "0.1 (Equipment -> 76, Sling -> 0.2)" hits))
    )
    (princ (strcat "\n!! Tim thay " (itoa (length zero1))
                   " text \"0.1\" (can dung 2) - Equipment/Sling weight CHUA sua, sua tay."))
  )

  ;; khoa lai layer
  (foreach l locked (vla-put-Lock l :vlax-true))
  (vla-EndUndoMark doc)
  (vla-Regen doc acAllViewports)

  ;; bao cao
  (princ "\n--- THAYSO: ket qua ---")
  (foreach p (append thayso:sub thayso:exact)
    (setq n (length (vl-remove-if-not '(lambda (h) (= h (car p))) hits)))
    (princ (strcat "\n" (if (= n 0) "!! KHONG THAY  " "OK x") (if (= n 0) "" (itoa n))
                   "  \"" (car p) "\" -> \"" (cdr p) "\""))
  )
  (princ "\nKich thuoc 7000 (working radius) KHONG sua - xem ghi chu.")
  (princ "\nSai thi go U de hoan tac.")
  (princ)
)

(princ "\nDa nap THAYSO.lsp - go THAYSO de thay so lieu.")
(princ)
