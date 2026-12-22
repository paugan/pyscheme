(display "case 1: ")
(display (+ 10 20 (+ 3 3)))
(newline)

(display "case 2: ")
(display (+ 10 20 30))
(newline)

(display "case 3: ")
(display (- 10))
(newline)

(display "case 4: ")
(display (- 10 5))
(newline)

(display "case 5: ")
(display (+ 7))
(newline)

(display "case 6: ")
(display (*))
(newline)

(display "case 7: ")
(display (* 10 20 30))
(newline)

(display "case 8: ")
(display (* -10))
(newline)

(display "case 9: ")
(display (* -10 20 30))
(newline)

(display "case 10: ")
(display (* -10 20 (* -3 -6)))
(newline)

(display "case 11: ")
(display (/ 2))
(newline)

(display "case 12: ")
(display (/ 2 3))
(newline)

(display "case 13: ")
(display (/ 2 3 4))
(newline)

(display "case 14: ")
(display (/ 3 4))
(newline)

(display "case 15: ")
(display (=))
(newline)

(display "case 16: ")
(display (= 10 10 10))
(newline)

(display "case 17: ")
(display #f)
(newline)

(display "case 18: ")
(display #t)
(newline)

(display "case 19: ")
(display (exact? 10))
(newline)

(display "case 20: ")
(display (exact? 10.0))
(newline)

(display "case 21: ")
(display (inexact? 10))
(newline)

(display "case 22: ")
(display (inexact? 10.0))
(newline)

(display "case 23: ")
(display (exact? (+ 2 8)))
(newline)

(display "case 24: ")
(display (exact? (+ 2 8.0)))
(newline)

#||#

;
;
;
;

(display "case 25: ")
(display '(10 20))
(newline)

(display "case 26: ")
(display ''(10 20))
(newline)

(display "case 27: ")
(display '''(10 20))
(newline)

(display "case 28: ")
(display (quote (quote (10 20))))
(newline)

(display "case 29: ")
(display '(quote (10 20)))
(newline)

(display "case 30: ")
(display '''(10 '(20 30)))
(newline)

(display "case 31: ")
(display (quote +))
(newline)

(display "case 32: ")
(display '+)
(newline)

(display "case 33: ")
(display "+")
(newline)

(display "case 34: ")
(display +)
(newline)

(display "case 35: ")
(display (exact? '10))
(newline)

(display "case 36: ")
(display (inexact? '10))
(newline)

(display "case 37: ")
(display (exact? '10.0))
(newline)

(display "case 38: ")
(display (inexact? '10.0))
(newline)

(display "case 39: ")
(display (exact? 'abc))
(newline)

(display "case 40: ")
(display (exact? '(10)))
(newline)

(display "case 41: ")
(display (exact? (+ 2 8)))
(newline)

(display "case 42: ")
(display (exact? (= 1 1)))
(newline)

(display "case 43: ")
(display (- (+ 3 3)))
(newline)

(display "case 44: ")
(display (- (+ 3 3)))
(newline)

(display "case 45: ")
(display (- 10))
(newline)

(display "case 46: ")
(display (- (+ 3.0 3)))
(newline)

(display "case 47: ")
(display (- -10))
(newline)

(display "case 48: ")
(display (- (+ 10 5) 3))
(newline)

(display "case 49: ")
(display (- 10 5))
(newline)

(display "case 50: ")
(display (- (+ 10 5)))
(newline)

#|(display "faulty case: ")
(display (- "a" 3))
(newline)|#

(display "case 51: ")
(display (/ 4 2))
(newline)

(display "case 52: ")
(display (/ 1))
(newline)

(display "case 53: ")
(display (/ 6 3))
(newline)

(display "case 54: ")
(display (/ -4 2))
(newline)

(display "case 55: ")
(display (/ 3 4))
(newline)

(display "case 56: ")
(display (+ (/ 4 2) 1))
(newline)
