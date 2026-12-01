use hidapi::DeviceInfo;
use windows_sys::Win32::Devices::{DeviceAndDriverInstallation::{
    CM_Get_Device_IDW, CM_Get_Device_Interface_PropertyW, CM_Get_Parent,
    CM_Locate_DevNodeW, CR_SUCCESS,
}, Properties::{DEVPKEY_Device_InstanceId, DEVPROP_TYPE_STRING}};

pub fn parent_id(device: &DeviceInfo) -> Option<String> {
    let path: Vec<u16> = device.path().to_str().ok()?.encode_utf16().chain([0]).collect();
    let mut buffer = [0u16; 512];
    let mut size = std::mem::size_of_val(&buffer) as u32;
    let mut property_type = 0;
    let mut node = 0;
    // Resolve the HID interface to its devnode, then walk up to the physical USB device.
    // The HID child can be recreated even when the physical USB instance is unchanged.
    if unsafe { CM_Get_Device_Interface_PropertyW(path.as_ptr(), &DEVPKEY_Device_InstanceId,
        &mut property_type, buffer.as_mut_ptr().cast(), &mut size, 0) } != CR_SUCCESS
        || property_type != DEVPROP_TYPE_STRING
        || unsafe { CM_Locate_DevNodeW(&mut node, buffer.as_ptr(), 0) } != CR_SUCCESS
    {
        return None;
    }
    let usb_prefix = format!("USB\\VID_{:04X}&PID_{:04X}\\", device.vendor_id(), device.product_id());
    loop {
        let mut parent = 0;
        if unsafe { CM_Get_Parent(&mut parent, node, 0) } != CR_SUCCESS
            || unsafe { CM_Get_Device_IDW(parent, buffer.as_mut_ptr(), buffer.len() as u32, 0) }
                != CR_SUCCESS
        {
            return None;
        }
        let end = buffer.iter().position(|&unit| unit == 0)?;
        let id = String::from_utf16(&buffer[..end]).ok()?.to_ascii_uppercase();
        if id.starts_with(&usb_prefix) {
            return Some(id);
        }
        node = parent;
    }
}
