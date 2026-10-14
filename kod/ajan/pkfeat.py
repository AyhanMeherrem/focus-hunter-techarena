"""PK şekil özellikleri: saf Python; hem toplayıcıda hem çözüm dosyasında birebir aynı metin kullanılır."""
PKX_SRC = '''
    def pkx(self, index, value):
        """Peak-shape features: log-space quadratic (Gaussian) fit around the best, right-side fall, counts."""
        import math
        fw = self.forward; b = self.best_index; bv = self.best_value
        fl = self.floor_level(); h = max(bv - fl, 1.0)
        sig = _sigma(fw) or 1.0
        pts = [(x - b, math.log(max(v - fl, 1.0))) for x, v in fw if abs(x - b) <= 40 and v - fl > 0.15 * h]
        curv = 0.0; vx = 0.0; res = 0.0
        if len(pts) >= 3:
            s0 = float(len(pts)); s1 = s2 = s3 = s4 = t0 = t1 = t2 = 0.0
            for x, y in pts:
                x2 = x * x
                s1 += x; s2 += x2; s3 += x2 * x; s4 += x2 * x2
                t0 += y; t1 += x * y; t2 += x2 * y
            det = s4 * (s2 * s0 - s1 * s1) - s3 * (s3 * s0 - s1 * s2) + s2 * (s3 * s1 - s2 * s2)
            if abs(det) > 1e-9:
                a2 = (t2 * (s2 * s0 - s1 * s1) - s3 * (t1 * s0 - s1 * t0) + s2 * (t1 * s1 - s2 * t0)) / det
                a1 = (s4 * (t1 * s0 - t0 * s1) - t2 * (s3 * s0 - s1 * s2) + s2 * (s3 * t0 - t1 * s2)) / det
                a0 = (s4 * (s2 * t0 - s1 * t1) - s3 * (s3 * t0 - s2 * t1) + t2 * (s3 * s1 - s2 * s2)) / det
                curv = a2
                vx = -a1 / (2 * a2) if a2 < 0 else 99.0
                res = math.sqrt(sum((a2 * x * x + a1 * x + a0 - y) ** 2 for x, y in pts) / len(pts))
        wfit = math.sqrt(-1.0 / (2 * curv)) if curv < 0 else 99.0
        wfit = min(wfit, 99.0)
        right = [v for x, v in fw if x > b]
        rmax = (max(right) - fl) / h if right else 1.0
        lc = [v for x, v in fw if b - 30 <= x < b]
        lmax = (max(lc) - fl) / h if lc else 0.0
        return [wfit / 50.0, max(min(vx, 99.0), -99.0) / 20.0, min(res, 5.0), float(len(pts)),
                float(len(right)), rmax, (bv - value) / h, lmax, (index - b) / max(wfit, 1.0),
                min(h / sig, 500.0) / 100.0, (bv - fl) / max(fl, 1.0), self.queries / 100.0]
'''
