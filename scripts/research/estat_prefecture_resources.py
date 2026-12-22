"""Fingerprint the population workbooks observed in the acquisition audit."""

WORKBOOK_SHA256 = {
    "annual/2006-table-03.xls": "fa782f2edd23d1b8c812e9f02b143731c619cb974844306b30c8012360cc3efa",
    "annual/2007-table-03.xls": "e57113c97fb9fd3231883521c8089d740f06426e0c44535484c549b4fb15e798",
    "annual/2008-table-03.xls": "2e59659999aa0566a3b52faef4f6e6626c551af7c107185a5752666a5c8af00a",
    "annual/2009-table-03.xls": "e387af4c610c6c12c4f6f74bbb04a8a7204702fda72f407b476386d53fdb5a33",
    "annual/2011-table-03.xls": "e81b8a50f810e9ff873e906894bfa1541937de632f1f9fec922a7f39761f7098",
    "annual/2012-table-03.xls": "0d982f0352abfec0e79359285a7e894ca52e665e46372485288389576c9757b6",
    "annual/2013-table-03.xls": "b57638874dd1b5f8559b23d4fc4af0d9d7b92d10f1a930c1d3a17543b5a29032",
    "annual/2014-table-03.xls": "e848765cdf08faf2a95c279136476e4584d3a3b5c4f83942a8260f22b5228c1f",
    "annual/2016-table-03.xls": "4fc086c7c052dd902ad57609481cb4568990abad1f854921baf4e945b6854de1",
    "annual/2017-table-03.xls": "02407b4e9c5c658269d8a47eca621c99f805381ddcd8d855d5b76e6d580dabe2",
    "annual/2018-table-03.xls": "d9022aa25304d21755ebea6ba3984e88ce40ec42097a8b9bed5b031e59fab974",
    "annual/2019-table-03.xlsx": "99b0654f4b9e676d7941434f18b15b37edf26f1674451544f08d13ba9b4dfd1c",
    "annual/2021-table-03.xlsx": "6b2e41908f2de3141232ef5d1b2a68939e9f9d745572f7399defc56a74e11f2e",
    "annual/2022-table-03.xlsx": "e512764a1168128ece0da99927da245d802d8f4487ce90556b23c9b39c9a27f5",
    "annual/2023-table-03.xlsx": "74e8eac39b36d9b7c33abb869b06e14539e538ed60a1ee40026c0f7a2afe4d43",
    "annual/2024-table-03.xlsx": "7016dc3f8d93f2c70674eec9c49a8d8a1a338d5b3e9939939d28633da239cc08",
    "annual/2025-table-02.xlsx": "665affc75d0e4066063c92cb83c781067bbc07d2732376480ea09a7230c50454",
    "annual/2007-table-02.xls": "1717afe40c8601acc4fb48e215a133807511bc99d988ab4dfece2c828b38076a",
    "annual/2008-table-02.xls": "f5b85e5ff98632cc2ab6822101fa9eec8110dd6214e69cbf12d8bbca1a4eed80",
    "annual/2009-table-02.xls": "ef30ecad60e59d2eba992e5acbe1078a7fd79610305c704898464912428dd61b",
    "annual/2010-table-02.xlsx": "026e7c31f51eef4d95a066ad6b05fff220a86c21c3aab3b22bfe3abe0af02ba1",
    "annual/2011-table-02.xls": "1297ec0e69e84c69f8373272fa60535d4dc7517a90faadc9a497d2d9ad169cdc",
    "annual/2012-table-02.xls": "65aeed6b5d6842438ebdcd52d23e7325e90640edd851aea03447c7c0948a4ca7",
    "annual/2013-table-02.xls": "ede55525c5a8c0d888737f5e3da114e41e0905fbb6c3357e6250dedaffc41c99",
    "annual/2014-table-02.xls": "5b324e36ae2f6cb8510b4d09ee1d12f7b84667df9da4693d93c8fb405d43a97c",
    "annual/2015-table-02.xls": "501380d6dd363e37616a5fdf435ce759ceef2bb0164b72dda8d0d97f4283663c",
    "annual/2016-table-02.xls": "4ef926d5c65e6b5db6bbc47db5d3ba1b1ca3d013bf0423a4b97fad30af749796",
    "annual/2017-table-02.xls": "dda7042211cdf61acd2792eb1c1de4717697c40d99b2fab62a2314c934f83be4",
    "annual/2018-table-02.xls": "2b27acd9b8d42a1f56aad6b834ac8b66df9fb75d25844e28d6a6d0d31df83599",
    "annual/2019-table-02.xlsx": "e675fc5660639f1fc29d732ed15333bea4f543dd1144c5070e35898b698513f4",
    "annual/2020-table-02.xls": "d1cdcf810f4eb8c5151e84a1a8417c47a8de516d732058a76269f7014975bcfe",
    "annual/2021-table-02.xlsx": "5acd98b56ab29648d39c780098826c8916cd5daddf663bcf72d1198e32aef226",
    "annual/2022-table-02.xlsx": "c91ad5d7dd29f067f0d20d27575e8fcc1ab1fb8dc7871b1393080a3b5e682fc2",
    "annual/2023-table-02.xlsx": "53a63aea1b02c672f25a9e9e563f9c698901a52e651dd8d2e81c2ef1092d1a47",
    "annual/2024-table-02.xlsx": "171c9930a3c881c42ded00fbaace83b4e6dd226d1a90cfddecd1daca2e376e82",
    "revised/2000-2020-table-05.xlsx": (
        "9e28da4c0ef8c2680577ad5ef0b0a78023d389113f66c85ab9e52bdbed89a1fc"
    ),
    "revised/2000-2020-table-09.xlsx": (
        "e978dbe684f2d38b6c86d35b59eaaa8a196b2e360e0271d5d7ef4a3f6b00d8ab"
    ),
    "revised/2000-2020-table-10.xlsx": (
        "171f76414f39348c6617891b49be2958f02bd91d4929cec9b6665090cc94ece8"
    ),
}
