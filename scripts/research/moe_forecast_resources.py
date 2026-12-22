"""Fingerprints and requested scopes of the ten MOE forecast responses."""

from datetime import datetime

# path, raw SHA-256, sidecar SHA-256, station identifiers, issue window
RESOURCES = (
    (
        "2020/pilot/pre-archive-tokyo.json",
        "7b05e06743e6b1a7293f6d6ca56105eb8e4dc7ee7dd852d1d7fcd017e3a4e7de",
        "6107b4e09412ce1031085314c3b685fbc30cd4bcc666b0bbaaf91a2bf3bcaae9",
        (44132,),
        datetime(2020, 8, 1, 6),
        datetime(2020, 8, 1, 6),
    ),
    (
        "2021/pilot/august-origin.json",
        "65b560e8534365b642d7ffb69f55a8afa90cac066cbf3d42910b36438565811a",
        "539cb06ff7e4eb45482b0cb1091d2d86ab2c99597b8a7bcec1018e1dd76b14bc",
        (14163, 44132, 91197),
        datetime(2021, 8, 1, 6),
        datetime(2021, 8, 1, 6),
    ),
    (
        "2023/pilot/august-origin.json",
        "6c43df4b4a182016f590a74733d7aeb305cb8b1a92963cfe5bd18817585805fe",
        "48d963c91f58576d5e740c193732d9dd485211ec70ec0e0c6d9d55a3bd09112b",
        (14163, 44132, 91197),
        datetime(2023, 8, 1, 6),
        datetime(2023, 8, 1, 6),
    ),
    (
        "2025/pilot/august-origin.json",
        "b3023cb15bd8abe249160111be46efc9eebab071b065e319ac6132ed66a004c7",
        "da2d8049adf9f5e861681b3e88f6be31d92ed015d456478d50bdbd291c2ed644",
        (14163, 44132, 91197),
        datetime(2025, 8, 1, 6),
        datetime(2025, 8, 1, 6),
    ),
    (
        "2026/pilot/august-origin.json",
        "c23cac305b5eaae52c64554d75730306de53e6bdcf1fdddd6fec46671429710d",
        "7667ded455bd5a280373bed9c1491b9fe36059477f2c045970c7673903c63f0a",
        (14163, 44132, 91197),
        datetime(2026, 8, 1, 6),
        datetime(2026, 8, 1, 6),
    ),
    (
        "2026/pilot/nanao-august-correction.json",
        "6b8d31888ad2be2c1d3c4e3ef7861f44fc24b179fd6a175d682fd2b00d00e7cb",
        "3fc1fc8bb59ed53fa466b4f284fadc8cfc283057c41db64984072799415c2c9d",
        (56146,),
        datetime(2026, 8, 28, 0),
        datetime(2026, 8, 29, 23),
    ),
    (
        "2026/pilot/tokyo-august-range.json",
        "0d056bfa32915784369ffea12260ab09106e12bff99f0ffe5e9803e080abfe57",
        "b8cdef3c641f3dc55d5e6fb756d67634b79d6009c91c1a5d914a52606f8e26b7",
        (44132,),
        datetime(2026, 8, 1, 0),
        datetime(2026, 8, 1, 23),
    ),
    (
        "2026/pilot/tokyo-july-correction.json",
        "1994871556bfa7c27e6ba5796c35048dbfba9890144c2339fc47a6ce6032afec",
        "2970e3a3f2ef5939d2dae5f7084355a4299877db53f6b8d41ee5f380214f256d",
        (44132,),
        datetime(2026, 7, 20, 0),
        datetime(2026, 7, 20, 23),
    ),
    (
        "2026/pilot/tokyo-september-outage.json",
        "8980e8f09f2572fbd27ac1df746596b505c95ac9fb8d2257df5142378ad9e747",
        "316ba06745090542037caf9ae247294672a54124de7dda4dd1c840c458190c3d",
        (44132,),
        datetime(2026, 9, 19, 0),
        datetime(2026, 9, 21, 23),
    ),
    (
        "2026/pilot/tokyo-september-redistribution.json",
        "9b77540639212596d4e8d508d649a7248fcc285aaaa5788a9316e90cfef25e60",
        "409a1834d78be0c992ac4cca544cc26ce8fba7735215d24c33a7309caf21ab42",
        (44132,),
        datetime(2026, 9, 9, 0),
        datetime(2026, 9, 9, 23),
    ),
)
