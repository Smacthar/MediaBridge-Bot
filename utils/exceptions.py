# Exceções do downloader

class MediaDownloadError(Exception):
    pass


class MediaDownloadTimeout(MediaDownloadError):
    pass


class MediaFileNotFound(MediaDownloadError):
    pass


class MediaProviderError(MediaDownloadError):
    pass


class MediaProcessError(MediaDownloadError):
    pass