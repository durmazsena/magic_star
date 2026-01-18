"""
Domain Enums for Project Celestial
Gesture mode definitions.
"""

from enum import Enum


class GestureMode(Enum):
    """
    El hareketlerine göre belirlenen modlar.
    Her mod farklı parçacık davranışı tetikler.
    """
    
    # Varsayılan - el algılanmadığında
    IDLE = "MOD_BOSTA"
    
    # İşaret parmağı - Kuyruklu yıldız efekti
    AKIS = "MOD_AKIS"
    
    # Avuç açık - Nebula/bulutsu efekti
    SERBEST = "MOD_SERBEST"
    
    # Yumruk - Kara delik efekti
    GIRDAP = "MOD_GIRDAP"
    
    # 2 parmak - 2'ye bölünme
    IKILI = "MOD_IKILI"
    
    # 3 parmak - 3'e bölünme
    UCLU = "MOD_UCLU"
    
    # 4 parmak - 4'e bölünme
    DORTLU = "MOD_DORTLU"
    
    # Yumruktan açığa geçiş - Supernova efekti
    PATLAMA = "MOD_PATLAMA"

