import pythoncom
from base import cond
from win32com.client import Dispatch, gencache
from tkinter import *
from global_var import * 
import win32com.client
import sys


# Класс - точка входа в приложение, связь с API компаса
# задействуется в логике более высоких уровней (kompasManipulator3d, kompasManipulator2d)
# через вызов app.api7.<здесь метод API>
# to5 и to7 конвертируют объекты api 7 и 5 версии в их аналоги в 5 и 7 соответственно
# через свойства api5 и api7 идет доступ к дочерним методам, описанным в документации к SDK
# если создан до запуска Компаса, вносит необратимые до перезагрузки изменения в реестр -- нужна перезагрузка ОС

# Constants for Kompas GUIDs
KOMPAS_CONSTANTS_GUID = "{75C9F5D0-B5B8-4526-8681-9903C567D2ED}"
KOMPAS_CONSTANTS_3D_GUID = "{2CAF168C-7961-4B90-9DA2-701419BEEFE3}"
KOMPAS_API5_GUID = "{0422828C-F174-495E-AC5D-D31014DBBE87}"
KOMPAS_API7_GUID = "{69AC2981-37C0-4379-84FD-5DD2F3C0A520}"

class KompasError(Exception):
    """Base exception for Kompas-related errors"""
    pass

class KompasNotInstalledError(KompasError):
    """Raised when Kompas is not installed"""
    pass

class KompasConnectionError(KompasError):
    """Raised when there's an error connecting to Kompas"""
    pass

class KompasApp:
    def __init__(self):
        try:
            # Initialize COM
            pythoncom.CoInitialize()
            
            # Load constants with error handling
            try:
                self.constants = gencache.EnsureModule(KOMPAS_CONSTANTS_GUID, 0, 1, 0).constants
                self.constants_3d = gencache.EnsureModule(KOMPAS_CONSTANTS_3D_GUID, 0, 1, 0).constants
            except Exception as e:
                raise KompasNotInstalledError(f"Failed to load Kompas constants: {str(e)}")

            # Connect to API5 with error handling
            try:
                self._api5 = gencache.EnsureModule(KOMPAS_API5_GUID, 0, 1, 0)
                kompas_app5 = Dispatch("Kompas.Application.5")
                self._object5 = self._api5.KompasObject(
                    kompas_app5._oleobj_.QueryInterface(
                        self._api5.KompasObject.CLSID, 
                        pythoncom.IID_IDispatch
                    )
                )
            except Exception as e:
                raise KompasConnectionError(f"Failed to connect to Kompas API5: {str(e)}")

            # Connect to API7 with error handling
            try:
                self._api7 = gencache.EnsureModule(KOMPAS_API7_GUID, 0, 1, 0)
                kompas_app7 = Dispatch("Kompas.Application.7")
                self._object7 = self.api7.IKompasAPIObject(
                    kompas_app7._oleobj_.QueryInterface(
                        self.api7.IKompasAPIObject.CLSID, 
                        pythoncom.IID_IDispatch
                    )
                )
            except Exception as e:
                raise KompasConnectionError(f"Failed to connect to Kompas API7: {str(e)}")

            # Connect to Kompas 3D interface
            print("Подключение к КОМПАС...")
            try:
                self.app7 = self._object7.Application
                self.app7.Visible = True
                self.application = self.api7.IApplication(
                    Dispatch("Kompas.Application.7")._oleobj_.QueryInterface(
                        self.api7.IApplication.CLSID, 
                        pythoncom.IID_IDispatch
                    )
                )
            except Exception as e:
                raise KompasConnectionError(f"Failed to connect to Kompas 3D interface: {str(e)}")

        except Exception as e:
            # Clean up COM if initialization fails
            pythoncom.CoUninitialize()
            raise

    def __del__(self):
        """Cleanup COM when object is destroyed"""
        try:
            pythoncom.CoUninitialize()
        except:
            pass

    @property
    def api7(self):
        return self._api7
    
    @property
    def object5(self):
        return self._object5
        
    @property
    def active_doc(self):
        return self.application.ActiveDocument

    @property
    def active_doc3d(self):
        doc = self.active_doc
        return self.api7.IKompasDocument3D(doc)
    
    @property
    def active_doc2d(self):
        doc = self.active_doc
        return self.api7.IKompasDocument2D(doc)    
    
    def to5(self, object):
        return self.object5.TransferInterface (object, 1, 2)
    
    def to7(self, object):
        return self.object5.TransferInterface (object, 2, 1)
    
    @property
    def active_doc_dim(self):
        return cond(
            [
                (self.active_doc.DocumentType == 2, 2),
                (self.active_doc.DocumentType == 4, 3),
            ],
            None
        )
    

def to_tuple(variant_entity):
    return cond(
        [
            (variant_entity is None, tuple([])),
            (type(variant_entity) == tuple, variant_entity),
        ],
        tuple([variant_entity])
    )

def to_list(variant_entity):
    return cond(
        [
            (variant_entity is None, []),
            (type(variant_entity) == list, variant_entity),
            (True, list(variant_entity))
        ],
        []
    )
