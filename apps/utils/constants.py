from enum import Enum

class CacheModules(Enum):
    CAR = 'car'
    FINANCES = 'finances'
    SUBSCRIPTIONS = 'subscriptions'

class CacheTypes(Enum):
    PREFS='prefs'
    SUBSCRIPTIONS='subscriptions'