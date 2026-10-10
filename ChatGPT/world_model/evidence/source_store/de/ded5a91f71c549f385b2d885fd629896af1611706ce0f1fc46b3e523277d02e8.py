"""Independent high-precision boundary-integral oracles; no cell_area imports.

Decimal trigonometry and Gauss-Legendre edge quadrature intentionally differ
from the maintained volume/moment integration and interval implementation.
"""
from decimal import Decimal, localcontext
from functools import lru_cache
import math

DECIMAL_PI = Decimal("3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628")


def dec(value):
    return Decimal.from_float(value) if type(value) is float else Decimal(value)


def sin_cos(x):
    square = x*x
    sin_term,cos_term = x,Decimal(1)
    sine,cosine = sin_term,cos_term
    for k in range(1,100):
        sin_term *= -square/Decimal((2*k)*(2*k+1))
        cos_term *= -square/Decimal((2*k-1)*(2*k))
        sine += sin_term
        cosine += cos_term
        if max(abs(sin_term),abs(cos_term)) < Decimal("1e-75"):
            return sine,cosine
    raise ArithmeticError("independent trig oracle did not converge")


def geographic_boundary_area(transform, cell_reference, row, col, radius):
    with localcontext() as ctx:
        ctx.prec=80
        t=tuple(dec(v) for v in transform)
        shift=Decimal(0) if cell_reference=="corner" else Decimal("-.5")
        points=[]
        for dr,dc in ((0,0),(0,1),(1,1),(1,0)):
            r,c=Decimal(row+dr)+shift,Decimal(col+dc)+shift
            points.append(((t[0]+t[1]*c+t[2]*r)*DECIMAL_PI/180,
                           (t[3]+t[4]*c+t[5]*r)*DECIMAL_PI/180))
        total=Decimal(0)
        for (l0,p0),(l1,p1) in zip(points,points[1:]+points[:1]):
            dl,dp=l1-l0,p1-p0
            if dp==0:
                integral=sin_cos(p0)[0]
            else:
                integral=(sin_cos(p0)[1]-sin_cos(p1)[1])/dp
            total+=dl*integral
        return abs(total)*dec(radius)**2


@lru_cache(maxsize=4)
def gauss_legendre(order=24):
    with localcontext() as ctx:
        ctx.prec=80
        rows=[]
        def polynomial(z):
            p0,p1=Decimal(1),z
            for k in range(2,order+1):
                p0,p1=p1,((2*k-1)*z*p1-(k-1)*p0)/k
            derivative=order*(z*p1-p0)/(z*z-1)
            return p1,derivative
        for i in range(1,order+1):
            z=dec(math.cos(math.pi*(i-.25)/(order+.5)))
            for _ in range(32):
                p,derivative=polynomial(z)
                update=p/derivative
                z-=update
                if abs(update)<Decimal("1e-70"):
                    break
            else:
                raise ArithmeticError("independent quadrature root did not converge")
            _,derivative=polynomial(z)
            rows.append((z,2/((1-z*z)*derivative*derivative)))
        if abs(sum(w for _,w in rows)-2)>Decimal("1e-65"):
            raise ArithmeticError("independent quadrature weights failed")
        return tuple(rows)


def polar_boundary_area(center_xy, ppd, row, col, radius, order=24):
    with localcontext() as ctx:
        ctx.prec=80
        x=dec(col)-dec(center_xy[0])
        y=dec(row)-dec(center_xy[1])
        xl,xh,yl,yh=x-Decimal(".5"),x+Decimal(".5"),y-Decimal(".5"),y+Decimal(".5")
        alpha=DECIMAL_PI/(180*dec(ppd))
        def green(x,y):
            q=alpha*alpha*(x*x+y*y)
            term,total=Decimal(".5"),Decimal(".5")
            for n in range(1,100):
                term *= -q/Decimal((2*n+1)*(2*n+2))
                total+=term
                if abs(term)<Decimal("1e-75"):
                    return total
            raise ArithmeticError("independent Green kernel did not converge")
        total=Decimal(0)
        for node,weight in gauss_legendre(order):
            xx,yy=x+node/2,y+node/2
            # Pair opposite edges before summation, avoiding subtraction of
            # huge nearly equal edge totals on a small distant native pixel.
            total+=weight/2*(xh*green(xh,yy)-xl*green(xl,yy)+yh*green(xx,yh)-yl*green(xx,yl))
        return total*(dec(radius)*alpha)**2
