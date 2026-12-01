
# from typing import Any, Dict, Optional


# class VietQRParseError(ValueError):
#     """Raised when a VietQR / EMVCo payload is malformed."""


# def parse_tlv(data: str) -> Dict[str, str]:
#     """
#     Parse EMVCo TLV data.

#     Each field has:
#         - 2 characters for tag
#         - 2 characters for value length
#         - N characters for value

#     Example:
#         "000201" -> {"00": "01"}
#     """
#     if not isinstance(data, str):
#         raise TypeError("TLV data must be a string.")

#     result: Dict[str, str] = {}
#     index = 0

#     while index < len(data):
#         if index + 4 > len(data):
#             raise VietQRParseError("Incomplete TLV header.")

#         tag = data[index:index + 2]
#         length_text = data[index + 2:index + 4]

#         if not tag.isdigit() or not length_text.isdigit():
#             raise VietQRParseError("Invalid TLV tag or length.")

#         length = int(length_text)
#         value_start = index + 4
#         value_end = value_start + length

#         if value_end > len(data):
#             raise VietQRParseError(
#                 f"TLV value for tag {tag} exceeds available data."
#             )

#         if tag in result:
#             raise VietQRParseError(f"Duplicate TLV tag: {tag}")

#         result[tag] = data[value_start:value_end]
#         index = value_end

#     return result


# def calculate_crc16(data: str) -> str:
#     """
#     Calculate CRC16-CCITT-FALSE.

#     Parameters:
#         data: ASCII-compatible QR payload.

#     Returns:
#         Four uppercase hexadecimal characters.
#     """
#     if not isinstance(data, str):
#         raise TypeError("CRC input must be a string.")

#     try:
#         raw_bytes = data.encode("ascii")
#     except UnicodeEncodeError as exc:
#         raise VietQRParseError(
#             "QR payload must contain ASCII characters."
#         ) from exc

#     crc = 0xFFFF

#     for byte in raw_bytes:
#         crc ^= byte << 8

#         for _ in range(8):
#             if crc & 0x8000:
#                 crc = ((crc << 1) ^ 0x1021) & 0xFFFF
#             else:
#                 crc = (crc << 1) & 0xFFFF

#     return f"{crc:04X}"



# def validate_crc(payload: str) -> Optional[bool]:
#     """
#     Validate the CRC field (tag 63).

#     Returns:
#         True  - CRC exists and is valid.
#         False - CRC exists but is invalid.
#         None  - CRC field is absent.
#     """
#     if not isinstance(payload, str):
#         raise TypeError("QR payload must be a string.")

#     fields = parse_tlv(payload)

#     if "63" not in fields:
#         return None

#     if list(fields.keys())[-1] != "63":
#         raise VietQRParseError("CRC field must be the final TLV field.")

#     if len(fields["63"]) != 4:
#         raise VietQRParseError("CRC field must contain 4 characters.")

#     crc_field_start = payload.rfind("6304")

#     if crc_field_start == -1 or crc_field_start + 8 != len(payload):
#         raise VietQRParseError("Invalid CRC field structure.")

#     crc_input = payload[:crc_field_start + 4]
#     expected_crc = calculate_crc16(crc_input)

#     return fields["63"].upper() == expected_crc



# def _parse_nested_fields(
#     fields: Dict[str, str],
#     tags: tuple
# ) -> Dict[str, Dict[str, str]]:
#     """Parse selected fields whose values contain nested TLV data."""
#     nested: Dict[str, Dict[str, str]] = {}

#     for tag in tags:
#         value = fields.get(tag)

#         if value is not None:
#             nested[tag] = parse_tlv(value)

#     return nested


# def parse_vietqr(payload: str) -> Dict[str, Any]:
#     """
#     Parse a VietQR / EMVCo payment QR payload.

#     This function only extracts information. It does not determine
#     whether the recipient or payment request is fraudulent.
#     """
#     if not isinstance(payload, str):
#         raise TypeError("QR payload must be a string.")

#     payload = payload.strip()

#     if not payload:
#         raise VietQRParseError("QR payload is empty.")

#     fields = parse_tlv(payload)

#     if fields.get("00") != "01":
#         raise VietQRParseError("Unsupported or invalid QR payload format.")

#     # Merchant account information is stored in tags 26 through 51.
#     merchant_account_tags = tuple(
#         f"{number:02d}" for number in range(26, 52)
#     )

#     merchant_accounts = _parse_nested_fields(
#         fields,
#         merchant_account_tags
#     )

#     # Additional data field (tag 62) may contain transfer information.
#     additional_data = _parse_nested_fields(fields, ("62",)).get("62", {})

#     # VietQR commonly uses tag 38 for its bank/account information.
#     vietqr_account_info = merchant_accounts.get("38", {})

#     gui = vietqr_account_info.get("00", "")
#     is_vietqr = gui == "A000000727"

#     amount_text = fields.get("54")
#     amount = None

#     if amount_text is not None:
#         try:
#             amount = float(amount_text)
#         except ValueError:
#             raise VietQRParseError("Invalid transaction amount.")

#         if amount < 0:
#             raise VietQRParseError("Transaction amount cannot be negative.")

#     crc_valid = validate_crc(payload)

#     return {
#         "payload_format": fields.get("00"),
#         "point_of_initiation_method": fields.get("01"),
#         "merchant_account_info": merchant_accounts,
#         "vietqr": {
#             "is_vietqr": is_vietqr,
#             "gui": gui or None,
#             "acquirer_id": vietqr_account_info.get("01"),
#             "account_id": vietqr_account_info.get("02"),
#             "service_code": vietqr_account_info.get("03"),
#         },
#         "merchant_category_code": fields.get("52"),
#         "transaction_currency": fields.get("53"),
#         "transaction_amount": amount,
#         "country_code": fields.get("58"),
#         "merchant_name": fields.get("59"),
#         "merchant_city": fields.get("60"),
#         "additional_data": additional_data,
#         "crc_valid": crc_valid,
#         "raw_fields": fields,
#     }


from typing import Any, Dict, Optional


class VietQRParseError(ValueError):
    """Raised when a VietQR / EMVCo payload is malformed."""


def parse_tlv(data: str) -> Dict[str, str]:
    """
    Parse EMVCo TLV data.

    Each field contains:
        - 2 characters for tag
        - 2 characters for value length
        - N characters for value
    """
    if not isinstance(data, str):
        raise TypeError("TLV data must be a string.")

    result: Dict[str, str] = {}
    index = 0

    while index < len(data):
        if index + 4 > len(data):
            raise VietQRParseError("Incomplete TLV header.")

        tag = data[index:index + 2]
        length_text = data[index + 2:index + 4]

        if not tag.isdigit() or not length_text.isdigit():
            raise VietQRParseError("Invalid TLV tag or length.")

        length = int(length_text)
        value_start = index + 4
        value_end = value_start + length

        if value_end > len(data):
            raise VietQRParseError(
                f"TLV value for tag {tag} exceeds available data."
            )

        if tag in result:
            raise VietQRParseError(f"Duplicate TLV tag: {tag}")

        result[tag] = data[value_start:value_end]
        index = value_end

    return result


def calculate_crc16(data: str) -> str:
    """Calculate CRC16-CCITT-FALSE."""
    if not isinstance(data, str):
        raise TypeError("CRC input must be a string.")

    try:
        raw_bytes = data.encode("ascii")
    except UnicodeEncodeError as exc:
        raise VietQRParseError(
            "QR payload must contain ASCII characters."
        ) from exc

    crc = 0xFFFF

    for byte in raw_bytes:
        crc ^= byte << 8

        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF

    return f"{crc:04X}"


def validate_crc(payload: str) -> Optional[bool]:
    """
    Validate CRC field (tag 63).

    Returns:
        True  - CRC exists and is valid.
        False - CRC exists but is invalid.
        None  - CRC field is absent.
    """
    if not isinstance(payload, str):
        raise TypeError("QR payload must be a string.")

    fields = parse_tlv(payload)

    if "63" not in fields:
        return None

    if list(fields.keys())[-1] != "63":
        raise VietQRParseError("CRC field must be the final TLV field.")

    if len(fields["63"]) != 4:
        raise VietQRParseError("CRC field must contain 4 characters.")

    crc_field_start = payload.rfind("6304")

    if crc_field_start == -1 or crc_field_start + 8 != len(payload):
        raise VietQRParseError("Invalid CRC field structure.")

    crc_input = payload[:crc_field_start + 4]
    expected_crc = calculate_crc16(crc_input)

    return fields["63"].upper() == expected_crc


def _parse_nested_fields(
    fields: Dict[str, str],
    tags: tuple,
) -> Dict[str, Dict[str, str]]:
    """Parse selected fields containing nested TLV data."""
    nested: Dict[str, Dict[str, str]] = {}

    for tag in tags:
        value = fields.get(tag)

        if value is not None:
            nested[tag] = parse_tlv(value)

    return nested


# def _extract_vietqr_account_info(
#     account_info: Dict[str, str],
# ) -> Dict[str, Optional[str]]:
#     """
#     Extract VietQR bank/account information.

#     Supports two formats:

#     Legacy:
#         00 = GUI
#         01 = acquirer ID
#         02 = account ID
#         03 = service code

#     Nested:
#         00 = GUI
#         01 = nested TLV:
#             00 = acquirer ID
#             01 = account ID
#         02 = service code
#     """
#     gui = account_info.get("00", "")

#     acquirer_id = account_info.get("01")
#     account_id = account_info.get("02")
#     service_code = account_info.get("03")

#     # Try interpreting tag 01 as nested TLV.
#     nested_account = None

#     if acquirer_id:
#         try:
#             candidate = parse_tlv(acquirer_id)

#             if "00" in candidate and "01" in candidate:
#                 nested_account = candidate

#         except VietQRParseError:
#             # The value may belong to the legacy format.
#             nested_account = None

#     if nested_account is not None:
#         acquirer_id = nested_account.get("00")
#         account_id = nested_account.get("01")

#         # Nested format stores service code in outer tag 02.
#         service_code = account_info.get("02")

#     return {
#         "gui": gui or None,
#         "acquirer_id": acquirer_id,
#         "account_id": account_id,
#         "service_code": service_code,
#     }


def _extract_vietqr_account_info(
    account_info: Dict[str, str],
) -> Dict[str, Optional[str]]:
    """
    Support both legacy and nested VietQR account structures.
    Malformed nested TLV must not silently fall back to legacy.
    """
    gui = account_info.get("00", "")

    outer_tag_02 = account_info.get("02", "")

    # Nested format:
    # 00 = GUI
    # 01 = nested TLV (00 = acquirer ID, 01 = account ID)
    # 02 = service code
    #
    # Legacy format:
    # 00 = GUI
    # 01 = acquirer ID
    # 02 = account ID
    # 03 = service code
    is_nested = (
        "01" in account_info
        and "03" not in account_info
        and outer_tag_02.startswith("QRIBFT")
    )

    if is_nested:
        nested_account = parse_tlv(account_info["01"])

        return {
            "gui": gui or None,
            "acquirer_id": nested_account.get("00"),
            "account_id": nested_account.get("01"),
            "service_code": outer_tag_02,
        }

    return {
        "gui": gui or None,
        "acquirer_id": account_info.get("01"),
        "account_id": account_info.get("02"),
        "service_code": account_info.get("03"),
    }

def parse_vietqr(payload: str) -> Dict[str, Any]:
    """
    Parse a VietQR / EMVCo payment QR payload.

    Extracts payment information only.
    Does not determine whether the recipient or payment request
    is fraudulent.
    """
    if not isinstance(payload, str):
        raise TypeError("QR payload must be a string.")

    payload = payload.strip()

    if not payload:
        raise VietQRParseError("QR payload is empty.")

    fields = parse_tlv(payload)

    if fields.get("00") != "01":
        raise VietQRParseError(
            "Unsupported or invalid QR payload format."
        )

    # Merchant account information: tags 26 through 51.
    merchant_account_tags = tuple(
        f"{number:02d}" for number in range(26, 52)
    )

    merchant_accounts = _parse_nested_fields(
        fields,
        merchant_account_tags,
    )

    # Additional data field: tag 62.
    additional_data = _parse_nested_fields(
        fields,
        ("62",),
    ).get("62", {})

    # VietQR commonly uses merchant account tag 38.
    vietqr_account_info = merchant_accounts.get("38", {})

    account_result = _extract_vietqr_account_info(
        vietqr_account_info
    )

    gui = account_result["gui"]
    is_vietqr = gui == "A000000727"

    # Transaction amount.
    amount_text = fields.get("54")
    amount = None

    if amount_text is not None:
        try:
            amount = float(amount_text)
        except ValueError as exc:
            raise VietQRParseError(
                "Invalid transaction amount."
            ) from exc

        if amount < 0:
            raise VietQRParseError(
                "Transaction amount cannot be negative."
            )

    crc_valid = validate_crc(payload)

    return {
        "payload_format": fields.get("00"),
        "point_of_initiation_method": fields.get("01"),
        "merchant_account_info": merchant_accounts,
        "vietqr": {
            "is_vietqr": is_vietqr,
            "gui": gui,
            "acquirer_id": account_result["acquirer_id"],
            "account_id": account_result["account_id"],
            "service_code": account_result["service_code"],
        },
        "merchant_category_code": fields.get("52"),
        "transaction_currency": fields.get("53"),
        "transaction_amount": amount,
        "country_code": fields.get("58"),
        "merchant_name": fields.get("59"),
        "merchant_city": fields.get("60"),
        "additional_data": additional_data,
        "crc_valid": crc_valid,
        "raw_fields": fields,
    }




