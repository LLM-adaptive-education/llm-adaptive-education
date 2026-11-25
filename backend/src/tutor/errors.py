"""Ortak hata türleri."""


class UserFacingError(Exception):
    """Mesajı kullanıcıya gösterilmek için yazılmış hata (ör. "dosya okunamadı: notlar.docx").
    İş kuyruğu bu hatalarda yalnızca mesajı bildirir; diğer hatalarda hata ayıklamak için sınıf
    adını da ekler."""
