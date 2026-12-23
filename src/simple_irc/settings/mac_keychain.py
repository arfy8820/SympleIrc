# Simple IRC Client. Copyright (c) 2026 SympleIRC. MIT licence: see LICENSE.md.
# SPDX-License-Identifier: MIT

"""Encrypt settings with a private key in the macOS login Keychain."""

from ctypes import CDLL, POINTER, byref, c_int32, c_long, c_void_p, string_at
from functools import lru_cache

_P = c_void_p
_TAG = b"org.sympleirc.settings.v1"


class Keychain:
    def __init__(self) -> None:
        cf = CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
        security = CDLL("/System/Library/Frameworks/Security.framework/Security")
        self.release = self.function(cf, "CFRelease", None, _P)
        self.make_data = self.function(cf, "CFDataCreate", _P, _P, _P, c_long)
        self.length = self.function(cf, "CFDataGetLength", c_long, _P)
        self.bytes = self.function(cf, "CFDataGetBytePtr", _P, _P)
        self.number = self.function(cf, "CFNumberCreate", _P, _P, c_long, _P)
        self.key_callbacks = byref((c_long * 6).in_dll(cf, "kCFTypeDictionaryKeyCallBacks"))
        self.value_callbacks = byref((c_long * 5).in_dll(cf, "kCFTypeDictionaryValueCallBacks"))
        self.make_dict = self.function(cf, "CFDictionaryCreate", _P, _P, _P, _P, c_long, _P, _P)
        self.find = self.function(security, "SecItemCopyMatching", c_int32, _P, POINTER(_P))
        self.generate = self.function(security, "SecKeyCreateRandomKey", _P, _P, _P)
        self.public = self.function(security, "SecKeyCopyPublicKey", _P, _P)
        self.encrypt = self.function(security, "SecKeyCreateEncryptedData", _P, _P, _P, _P, _P)
        self.decrypt = self.function(security, "SecKeyCreateDecryptedData", _P, _P, _P, _P, _P)
        self.constants = {
            name: _P.in_dll(security, "kSec" + name).value
            for name in (
                "Class",
                "ClassKey",
                "AttrKeyType",
                "AttrKeyTypeECSECPrimeRandom",
                "AttrKeyClass",
                "AttrKeyClassPrivate",
                "AttrApplicationTag",
                "ReturnRef",
                "AttrIsPermanent",
                "PrivateKeyAttrs",
                "AttrKeySizeInBits",
                "KeyAlgorithmECIESEncryptionCofactorVariableIVX963SHA256AESGCM",
            )
        }
        self.true = _P.in_dll(cf, "kCFBooleanTrue").value

    @staticmethod
    def function(library, name, result, *args):
        function = getattr(library, name)
        function.restype, function.argtypes = result, args
        return function

    def dictionary(self, **values):
        keys = (_P * len(values))(*(self.constants[key] for key in values))
        items = (_P * len(values))(*values.values())
        return self.make_dict(None, keys, items, len(values), self.key_callbacks, self.value_callbacks)

    def key(self, create: bool):
        tag = self.make_data(None, _TAG, len(_TAG))
        try:
            kind = self.constants["AttrKeyTypeECSECPrimeRandom"]
            query = self.dictionary(
                Class=self.constants["ClassKey"],
                AttrKeyType=kind,
                AttrKeyClass=self.constants["AttrKeyClassPrivate"],
                AttrApplicationTag=tag,
                ReturnRef=self.true,
            )
            try:
                key = _P()
                status = self.find(query, byref(key))
            finally:
                self.release(query)
            if status == 0:
                return key
            if not create or status != -25300:  # errSecItemNotFound
                return None
            size = self.number(None, 3, byref(c_int32(256)))  # kCFNumberSInt32Type
            private = self.dictionary(AttrApplicationTag=tag, AttrIsPermanent=self.true)
            try:
                attributes = self.dictionary(
                    AttrKeyType=kind, AttrKeySizeInBits=size, PrivateKeyAttrs=private
                )
                try:
                    error = _P()
                    try:
                        return self.generate(attributes, byref(error))
                    finally:
                        if error:
                            self.release(error)
                finally:
                    self.release(attributes)
            finally:
                self.release(private)
                self.release(size)
        finally:
            self.release(tag)

    def crypt(self, data: bytes, encrypt: bool) -> bytes | None:
        key = self.key(create=encrypt)
        if not key:
            return None
        if encrypt:
            public = self.public(key)
            self.release(key)
            key = public
            if not key:
                return None
        given = self.make_data(None, data, len(data))
        try:
            algorithm = self.constants["KeyAlgorithmECIESEncryptionCofactorVariableIVX963SHA256AESGCM"]
            operation = self.encrypt if encrypt else self.decrypt
            error = _P()
            result = operation(key, algorithm, given, byref(error))
            if error:
                self.release(error)
            if not result:
                return None
            try:
                return string_at(self.bytes(result), self.length(result))
            finally:
                self.release(result)
        finally:
            self.release(given)
            self.release(key)


@lru_cache(maxsize=1)
def keychain() -> Keychain:
    return Keychain()
