import React, { useEffect, useState } from 'react';
import { Modal, Form, Input, Select, DatePicker, InputNumber, message } from 'antd';
import type { Marker, MarkerType } from '../types';
import dayjs from 'dayjs';

interface MarkerFormProps {
  visible: boolean;
  marker?: Marker | null;
  stockId: number;
  defaultDate?: string;
  onCancel: () => void;
  onSubmit: (data: Partial<Marker>) => Promise<void>;
}

const MarkerForm: React.FC<MarkerFormProps> = ({
  visible,
  marker,
  stockId,
  defaultDate,
  onCancel,
  onSubmit,
}) => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [markerType, setMarkerType] = useState<MarkerType>('buy');

  useEffect(() => {
    if (visible) {
      if (marker) {
        form.setFieldsValue({
          type: marker.type,
          date: marker.date ? dayjs(marker.date) : null,
          price: marker.price ? parseFloat(marker.price) : null,
          reason: marker.reason,
          trade_type: marker.trade_type,
          stop_loss: marker.stop_loss ? parseFloat(marker.stop_loss) : null,
          take_profit: marker.take_profit ? parseFloat(marker.take_profit) : null,
        });
        setMarkerType(marker.type);
      } else {
        form.resetFields();
        if (defaultDate) {
          form.setFieldValue('date', dayjs(defaultDate));
        }
        setMarkerType('buy');
      }
    }
  }, [visible, marker, defaultDate, form]);

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields();
      setLoading(true);

      // 构建基础数据
      const data: any = {
        type: values.type,
        date: values.date.format('YYYY-MM-DD'),
        reason: values.reason || null,
      };

      // 新建模式：需要 stock_id
      // 编辑模式：不需要 stock_id（通过 marker_id 识别）
      if (!marker) {
        data.stock_id = stockId;
      }

      if (values.type !== 'insight') {
        data.price = values.price || null;  // 直接发送数字
        data.trade_type = values.trade_type || null;
      }

      if (values.type === 'buy') {
        data.stop_loss = values.stop_loss || null;  // 直接发送数字
        data.take_profit = values.take_profit || null;  // 直接发送数字
      }

      await onSubmit(data);
      message.success(marker ? '更新成功' : '创建成功');
      onCancel();
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      title={marker ? '编辑标记' : '添加标记'}
      open={visible}
      onCancel={onCancel}
      onOk={handleSubmit}
      confirmLoading={loading}
      destroyOnClose
    >
      <Form form={form} layout="vertical" initialValues={{ type: 'buy' }}>
        <Form.Item name="type" label="标记类型" rules={[{ required: true }]}>
          <Select onChange={(v) => setMarkerType(v)}>
            <Select.Option value="buy">买入点</Select.Option>
            <Select.Option value="sell">卖出点</Select.Option>
            <Select.Option value="insight">感悟</Select.Option>
          </Select>
        </Form.Item>

        <Form.Item name="date" label="日期" rules={[{ required: true }]}>
          <DatePicker style={{ width: '100%' }} />
        </Form.Item>

        {markerType !== 'insight' && (
          <>
            <Form.Item name="price" label={markerType === 'buy' ? '买入价格' : '卖出价格'} rules={[{ required: true }]}>
              <InputNumber style={{ width: '100%' }} precision={2} min={0} />
            </Form.Item>

            <Form.Item name="trade_type" label="交易类型">
              <Select allowClear>
                <Select.Option value="long">长期</Select.Option>
                <Select.Option value="swing">波动</Select.Option>
              </Select>
            </Form.Item>
          </>
        )}

        {markerType === 'buy' && (
          <>
            <Form.Item name="stop_loss" label="止损点位">
              <InputNumber style={{ width: '100%' }} precision={2} min={0} />
            </Form.Item>
            <Form.Item name="take_profit" label="止盈点位">
              <InputNumber style={{ width: '100%' }} precision={2} min={0} />
            </Form.Item>
          </>
        )}

        <Form.Item name="reason" label={markerType === 'insight' ? '感悟内容' : '理由'}>
          <Input.TextArea rows={4} placeholder={markerType === 'insight' ? '记录你的感悟、总结和判断...' : '填写买入/卖出理由...'} />
        </Form.Item>
      </Form>
    </Modal>
  );
};

export default MarkerForm;
